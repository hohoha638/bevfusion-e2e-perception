"""
多目标跟踪损失函数

包含:
1. 嵌入对比损失 (Embedding Contrastive Loss)
2. 轨迹预测损失 (Trajectory Prediction Loss)
3. ID分类损失 (ID Classification Loss)
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from mmdet.models.builder import LOSSES


@LOSSES.register_module()
class TrackingLoss(nn.Module):
    """
    多目标跟踪损失
    
    Args:
        embedding_loss_weight (float): 嵌入损失权重
        trajectory_loss_weight (float): 轨迹损失权重
        id_loss_weight (float): ID损失权重
        temperature (float): 对比学习温度参数
        margin (float): triplet loss margin
    """
    
    def __init__(self, 
                 embedding_loss_weight=1.0,
                 trajectory_loss_weight=1.0,
                 id_loss_weight=0.5,
                 temperature=0.07,
                 margin=0.5):
        super().__init__()
        self.embedding_loss_weight = embedding_loss_weight
        self.trajectory_loss_weight = trajectory_loss_weight
        self.id_loss_weight = id_loss_weight
        self.temperature = temperature
        self.margin = margin
    
    def forward(self, 
                pred_embeds,      # [B, N, D] 预测的目标嵌入
                pred_trajectories, # [B, N, T, 2] 预测的轨迹
                gt_track_ids,     # [B, N] 真值跟踪ID (-1表示无效)
                gt_trajectories=None,  # [B, N, T, 2] 真值轨迹
                valid_mask=None): # [B, N] 有效目标掩码
        """
        计算跟踪损失
        
        Returns:
            dict: 损失字典
        """
        losses = {}
        
        # 创建有效掩码
        if valid_mask is None:
            valid_mask = (gt_track_ids >= 0).float()
        
        # 1. 嵌入对比损失
        if self.embedding_loss_weight > 0 and pred_embeds is not None:
            embed_loss = self.embedding_contrastive_loss(
                pred_embeds, gt_track_ids, valid_mask
            )
            losses['loss_track_embed'] = embed_loss * self.embedding_loss_weight
        
        # 2. 轨迹预测损失
        if self.trajectory_loss_weight > 0 and pred_trajectories is not None and gt_trajectories is not None:
            traj_loss = self.trajectory_loss(
                pred_trajectories, gt_trajectories, valid_mask
            )
            losses['loss_trajectory'] = traj_loss * self.trajectory_loss_weight
        
        # 3. ID分类损失（如果有预测的ID）
        if self.id_loss_weight > 0:
            # 这里可以添加ID分类损失
            pass
        
        return losses
    
    def embedding_contrastive_loss(self, embeds, track_ids, valid_mask):
        """
        嵌入对比学习损失
        
        使用InfoNCE损失：同一ID的嵌入应该相似，不同ID的嵌入应该远离
        
        Args:
            embeds: [B, N, D] 嵌入向量
            track_ids: [B, N] 跟踪ID
            valid_mask: [B, N] 有效掩码
        """
        B, N, D = embeds.shape
        device = embeds.device
        
        # 归一化嵌入
        embeds_norm = F.normalize(embeds, dim=-1)  # [B, N, D]
        
        # 计算相似度矩阵
        sim_matrix = torch.bmm(embeds_norm, embeds_norm.transpose(1, 2))  # [B, N, N]
        sim_matrix = sim_matrix / self.temperature
        
        # 构建正样本掩码（同一ID的不同实例）
        id_matrix = track_ids.unsqueeze(2) == track_ids.unsqueeze(1)  # [B, N, N]
        pos_mask = id_matrix.float()
        
        # 去除对角线（自己和自己）
        eye_mask = torch.eye(N, device=device).unsqueeze(0).bool()
        pos_mask = pos_mask.masked_fill(eye_mask, 0.0)
        
        # 构建负样本掩码（不同ID）
        neg_mask = (~id_matrix).float()
        neg_mask = neg_mask.masked_fill(eye_mask, 0.0)
        
        # 应用有效掩码
        valid_matrix = valid_mask.unsqueeze(2) * valid_mask.unsqueeze(1)  # [B, N, N]
        pos_mask = pos_mask * valid_matrix
        neg_mask = neg_mask * valid_matrix
        
        # 计算对比损失
        loss = 0.0
        num_valid = 0
        
        for b in range(B):
            # 每个样本单独计算
            sim_b = sim_matrix[b]  # [N, N]
            pos_mask_b = pos_mask[b]  # [N, N]
            neg_mask_b = neg_mask[b]  # [N, N]
            
            # 对每个anchor计算损失
            for i in range(N):
                if valid_mask[b, i] == 0:
                    continue
                
                # 正样本
                pos_sim = sim_b[i] * pos_mask_b[i]
                num_pos = pos_mask_b[i].sum()
                
                if num_pos == 0:
                    continue
                
                # 负样本
                neg_sim = sim_b[i] * neg_mask_b[i]
                
                # InfoNCE损失
                # log( exp(pos) / (exp(pos) + sum(exp(neg))) )
                pos_exp = torch.exp(pos_sim).sum()
                neg_exp = torch.exp(neg_sim).sum()
                
                loss_i = -torch.log(pos_exp / (pos_exp + neg_exp + 1e-8))
                loss += loss_i
                num_valid += 1
        
        if num_valid > 0:
            loss = loss / num_valid
        else:
            loss = torch.tensor(0.0, device=device)
        
        return loss
    
    def trajectory_loss(self, pred_traj, gt_traj, valid_mask):
        """
        轨迹预测损失
        
        Args:
            pred_traj: [B, N, T, 2] 预测轨迹
            gt_traj: [B, N, T, 2] 真值轨迹
            valid_mask: [B, N] 有效掩码
        """
        B, N, T, _ = pred_traj.shape
        
        # 计算L1损失
        diff = torch.abs(pred_traj - gt_traj)  # [B, N, T, 2]
        
        # 应用掩码
        mask = valid_mask.unsqueeze(2).unsqueeze(3)  # [B, N, 1, 1]
        mask = mask.expand_as(diff)
        
        # 加权损失（未来时间步权重更大）
        time_weights = torch.linspace(1.0, 2.0, T, device=pred_traj.device)
        time_weights = time_weights.view(1, 1, T, 1)
        
        loss = (diff * mask * time_weights).sum() / (mask.sum() + 1e-8)
        
        return loss
    
    def triplet_loss(self, embeds, track_ids, valid_mask):
        """
        Triplet损失（备用实现）
        
        Args:
            embeds: [B, N, D] 嵌入向量
            track_ids: [B, N] 跟踪ID
            valid_mask: [B, N] 有效掩码
        """
        B, N, D = embeds.shape
        device = embeds.device
        
        # 归一化
        embeds_norm = F.normalize(embeds, dim=-1)
        
        loss = 0.0
        num_triplets = 0
        
        for b in range(B):
            embeds_b = embeds_norm[b]  # [N, D]
            ids_b = track_ids[b]  # [N]
            valid_b = valid_mask[b]  # [N]
            
            # 对每个anchor
            for i in range(N):
                if not valid_b[i]:
                    continue
                
                anchor = embeds_b[i]
                anchor_id = ids_b[i]
                
                # 找正样本（同一ID）
                pos_mask = (ids_b == anchor_id) & valid_b & (torch.arange(N, device=device) != i)
                if pos_mask.sum() == 0:
                    continue
                
                # 找负样本（不同ID）
                neg_mask = (ids_b != anchor_id) & valid_b
                if neg_mask.sum() == 0:
                    continue
                
                # 随机选择一个正样本和一个负样本
                pos_idx = torch.multinomial(pos_mask.float(), 1)[0]
                neg_idx = torch.multinomial(neg_mask.float(), 1)[0]
                
                positive = embeds_b[pos_idx]
                negative = embeds_b[neg_idx]
                
                # 计算triplet损失
                pos_dist = (anchor - positive).pow(2).sum()
                neg_dist = (anchor - negative).pow(2).sum()
                
                loss_i = F.relu(pos_dist - neg_dist + self.margin)
                loss += loss_i
                num_triplets += 1
        
        if num_triplets > 0:
            loss = loss / num_triplets
        else:
            loss = torch.tensor(0.0, device=device)
        
        return loss


@LOSSES.register_module()
class TrajectoryLoss(nn.Module):
    """
    轨迹预测损失（独立版本）
    
    支持多种损失：
    - L1/L2损失
    - Huber损失
    - 端点误差
    """
    
    def __init__(self,
                 loss_type='l1',  # 'l1', 'l2', 'huber'
                 endpoint_weight=2.0,
                 time_weighted=True):
        super().__init__()
        self.loss_type = loss_type
        self.endpoint_weight = endpoint_weight
        self.time_weighted = time_weighted
    
    def forward(self, pred_traj, gt_traj, valid_mask=None):
        """
        Args:
            pred_traj: [B, N, T, 2]
            gt_traj: [B, N, T, 2]
            valid_mask: [B, N] or [B, N, T]
        """
        B, N, T, _ = pred_traj.shape
        
        # 计算基础损失
        if self.loss_type == 'l1':
            loss = F.l1_loss(pred_traj, gt_traj, reduction='none')
        elif self.loss_type == 'l2':
            loss = F.mse_loss(pred_traj, gt_traj, reduction='none')
        elif self.loss_type == 'huber':
            loss = F.smooth_l1_loss(pred_traj, gt_traj, reduction='none')
        else:
            raise ValueError(f"Unknown loss type: {self.loss_type}")
        
        # 应用时间权重
        if self.time_weighted:
            time_weights = torch.linspace(1.0, self.endpoint_weight, T, 
                                         device=pred_traj.device)
            time_weights = time_weights.view(1, 1, T, 1)
            loss = loss * time_weights
        
        # 应用有效掩码
        if valid_mask is not None:
            if valid_mask.dim() == 2:  # [B, N]
                mask = valid_mask.unsqueeze(2).unsqueeze(3)  # [B, N, 1, 1]
                mask = mask.expand_as(loss)
            else:  # [B, N, T]
                mask = valid_mask.unsqueeze(3)  # [B, N, T, 1]
                mask = mask.expand_as(loss)
            
            loss = (loss * mask).sum() / (mask.sum() + 1e-8)
        else:
            loss = loss.mean()
        
        return loss
