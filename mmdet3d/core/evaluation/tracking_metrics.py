"""
多目标跟踪评估指标

实现常用的MOT指标:
- MOTA (Multiple Object Tracking Accuracy)
- MOTP (Multiple Object Tracking Precision)
- IDF1 (ID F1 Score)
- MT/ML/PT (Mostly Tracked/Lost/Partially Tracked)
- FP/FN (False Positives/Negatives)
- ID Switch (ID切换次数)
"""

import numpy as np
from collections import defaultdict
try:
    import motmetrics as mm
    MOTMETRICS_AVAILABLE = True
except ImportError:
    MOTMETRICS_AVAILABLE = False
    print("Warning: motmetrics not installed. Install with: pip install motmetrics")


class TrackingMetrics:
    """
    多目标跟踪评估器
    
    使用方法:
        metrics = TrackingMetrics()
        
        for frame_id in range(num_frames):
            metrics.update(
                frame_id=frame_id,
                gt_ids=gt_track_ids,
                gt_boxes=gt_boxes_3d,
                pred_ids=pred_track_ids,
                pred_boxes=pred_boxes_3d
            )
        
        results = metrics.compute()
        print(f"MOTA: {results['MOTA']:.3f}")
    """
    
    def __init__(self, distance_threshold=2.0):
        """
        Args:
            distance_threshold: 匹配距离阈值（米）
        """
        if not MOTMETRICS_AVAILABLE:
            raise ImportError("motmetrics not available")
        
        self.distance_threshold = distance_threshold
        self.accumulator = mm.MOTAccumulator(auto_id=True)
        self.frame_data = []
    
    def update(self, frame_id, gt_ids, gt_boxes, pred_ids, pred_boxes):
        """
        更新评估器
        
        Args:
            frame_id: 帧ID
            gt_ids: 真值ID列表 [N]
            gt_boxes: 真值3D框 [N, 7+] (x,y,z,w,h,l,yaw,...)
            pred_ids: 预测ID列表 [M]
            pred_boxes: 预测3D框 [M, 7+]
        """
        # 转换为numpy
        if not isinstance(gt_ids, np.ndarray):
            gt_ids = np.array(gt_ids)
        if not isinstance(gt_boxes, np.ndarray):
            gt_boxes = np.array(gt_boxes)
        if not isinstance(pred_ids, np.ndarray):
            pred_ids = np.array(pred_ids)
        if not isinstance(pred_boxes, np.ndarray):
            pred_boxes = np.array(pred_boxes)
        
        # 计算距离矩阵
        if len(gt_boxes) == 0 or len(pred_boxes) == 0:
            distances = np.empty((0, 0))
        else:
            distances = self._compute_distances(gt_boxes, pred_boxes)
        
        # 更新累加器
        self.accumulator.update(
            gt_ids.tolist(),
            pred_ids.tolist(),
            distances,
            frameid=frame_id
        )
        
        # 保存帧数据
        self.frame_data.append({
            'frame_id': frame_id,
            'num_gt': len(gt_ids),
            'num_pred': len(pred_ids),
            'gt_ids': gt_ids,
            'pred_ids': pred_ids
        })
    
    def compute(self):
        """
        计算所有指标
        
        Returns:
            dict: 指标字典
        """
        mh = mm.metrics.create()
        
        # 计算详细指标
        summary = mh.compute(
            self.accumulator,
            metrics=[
                'mota', 'motp', 'num_frames',
                'idf1', 'idp', 'idr',
                'recall', 'precision',
                'num_objects', 'num_predictions',
                'num_matches', 'num_false_positives', 'num_misses',
                'num_switches', 'num_fragmentations',
                'mostly_tracked', 'partially_tracked', 'mostly_lost'
            ],
            name='tracking'
        )
        
        # 提取结果
        results = {
            # 核心指标
            'MOTA': float(summary['mota'].values[0]) if not summary.empty else 0.0,
            'MOTP': float(summary['motp'].values[0]) if not summary.empty else 0.0,
            'IDF1': float(summary['idf1'].values[0]) if not summary.empty else 0.0,
            'IDP': float(summary['idp'].values[0]) if not summary.empty else 0.0,
            'IDR': float(summary['idr'].values[0]) if not summary.empty else 0.0,
            
            # 准确率/召回率
            'Recall': float(summary['recall'].values[0]) if not summary.empty else 0.0,
            'Precision': float(summary['precision'].values[0]) if not summary.empty else 0.0,
            
            # 统计数
            'GT': int(summary['num_objects'].values[0]) if not summary.empty else 0,
            'Pred': int(summary['num_predictions'].values[0]) if not summary.empty else 0,
            'Matches': int(summary['num_matches'].values[0]) if not summary.empty else 0,
            'FP': int(summary['num_false_positives'].values[0]) if not summary.empty else 0,
            'FN': int(summary['num_misses'].values[0]) if not summary.empty else 0,
            'IDs': int(summary['num_switches'].values[0]) if not summary.empty else 0,
            'Frag': int(summary['num_fragmentations'].values[0]) if not summary.empty else 0,
            
            # 轨迹状态
            'MT': int(summary['mostly_tracked'].values[0]) if not summary.empty else 0,
            'PT': int(summary['partially_tracked'].values[0]) if not summary.empty else 0,
            'ML': int(summary['mostly_lost'].values[0]) if not summary.empty else 0,
            
            'num_frames': len(self.frame_data),
        }
        
        return results
    
    def _compute_distances(self, boxes1, boxes2):
        """
        计算3D框之间的中心距离
        
        Args:
            boxes1: [N, 7+] (x,y,z,...)
            boxes2: [M, 7+]
        
        Returns:
            distances: [N, M] 距离矩阵
        """
        centers1 = boxes1[:, :3]  # [N, 3]
        centers2 = boxes2[:, :3]  # [M, 3]
        
        # 计算欧氏距离
        distances = np.linalg.norm(
            centers1[:, np.newaxis, :] - centers2[np.newaxis, :, :],
            axis=-1
        )
        
        return distances
    
    def get_summary_string(self):
        """获取摘要字符串"""
        results = self.compute()
        
        summary = f"""
╔══════════════════════════════════════════════╗
║       Multi-Object Tracking Results          ║
╠══════════════════════════════════════════════╣
║ Core Metrics:                                ║
║   MOTA:      {results['MOTA']:>6.2%}                        ║
║   MOTP:      {results['MOTP']:>6.3f} m                      ║
║   IDF1:      {results['IDF1']:>6.2%}                        ║
║                                              ║
║ Detection Metrics:                           ║
║   Recall:    {results['Recall']:>6.2%}                        ║
║   Precision: {results['Precision']:>6.2%}                        ║
║                                              ║
║ Statistics:                                  ║
║   GT Objects:       {results['GT']:>6}                  ║
║   Predictions:      {results['Pred']:>6}                  ║
║   Matches:          {results['Matches']:>6}                  ║
║   False Positives:  {results['FP']:>6}                  ║
║   False Negatives:  {results['FN']:>6}                  ║
║   ID Switches:      {results['IDs']:>6}                  ║
║   Fragmentations:   {results['Frag']:>6}                  ║
║                                              ║
║ Track Status:                                ║
║   Mostly Tracked:   {results['MT']:>6}                  ║
║   Partially Tracked:{results['PT']:>6}                  ║
║   Mostly Lost:      {results['ML']:>6}                  ║
╚══════════════════════════════════════════════╝
"""
        return summary
    
    def reset(self):
        """重置评估器"""
        self.accumulator = mm.MOTAccumulator(auto_id=True)
        self.frame_data = []


class TrajectoryMetrics:
    """
    轨迹预测评估指标
    
    评估指标:
    - ADE (Average Displacement Error): 平均位移误差
    - FDE (Final Displacement Error): 终点位移误差
    - Miss Rate: 在阈值内的miss率
    """
    
    def __init__(self, future_steps=6, thresholds=[0.5, 1.0, 2.0]):
        """
        Args:
            future_steps: 预测的未来时间步数
            thresholds: 评估阈值列表（米）
        """
        self.future_steps = future_steps
        self.thresholds = thresholds
        
        self.ade_list = []
        self.fde_list = []
        self.miss_count = {th: 0 for th in thresholds}
        self.total_count = 0
    
    def update(self, pred_traj, gt_traj, valid_mask=None):
        """
        更新评估器
        
        Args:
            pred_traj: [N, T, 2] 预测轨迹
            gt_traj: [N, T, 2] 真值轨迹
            valid_mask: [N] 有效目标掩码
        """
        if not isinstance(pred_traj, np.ndarray):
            pred_traj = np.array(pred_traj)
        if not isinstance(gt_traj, np.ndarray):
            gt_traj = np.array(gt_traj)
        
        N = len(pred_traj)
        
        if valid_mask is None:
            valid_mask = np.ones(N, dtype=bool)
        elif not isinstance(valid_mask, np.ndarray):
            valid_mask = np.array(valid_mask, dtype=bool)
        
        # 计算每个目标的误差
        for i in range(N):
            if not valid_mask[i]:
                continue
            
            pred = pred_traj[i]  # [T, 2]
            gt = gt_traj[i]      # [T, 2]
            
            # ADE: 所有时间步的平均误差
            distances = np.linalg.norm(pred - gt, axis=-1)  # [T]
            ade = distances.mean()
            self.ade_list.append(ade)
            
            # FDE: 最后一个时间步的误差
            fde = distances[-1]
            self.fde_list.append(fde)
            
            # Miss Rate: 统计在各阈值下的miss
            for th in self.thresholds:
                if fde > th:
                    self.miss_count[th] += 1
            
            self.total_count += 1
    
    def compute(self):
        """计算指标"""
        if self.total_count == 0:
            return {
                'ADE': 0.0,
                'FDE': 0.0,
                **{f'MissRate@{th}': 0.0 for th in self.thresholds}
            }
        
        results = {
            'ADE': float(np.mean(self.ade_list)),
            'FDE': float(np.mean(self.fde_list)),
        }
        
        # Miss Rate
        for th in self.thresholds:
            miss_rate = self.miss_count[th] / self.total_count
            results[f'MissRate@{th}'] = float(miss_rate)
        
        return results
    
    def get_summary_string(self):
        """获取摘要字符串"""
        results = self.compute()
        
        summary = f"""
╔══════════════════════════════════════════════╗
║       Trajectory Prediction Results          ║
╠══════════════════════════════════════════════╣
║ ADE: {results['ADE']:>6.3f} m                             ║
║ FDE: {results['FDE']:>6.3f} m                             ║
║                                              ║
║ Miss Rate:                                   ║
"""
        for th in self.thresholds:
            key = f'MissRate@{th}'
            summary += f"║   @ {th}m: {results[key]:>6.2%}                          ║\n"
        
        summary += "╚══════════════════════════════════════════════╝"
        
        return summary
    
    def reset(self):
        """重置评估器"""
        self.ade_list = []
        self.fde_list = []
        self.miss_count = {th: 0 for th in self.thresholds}
        self.total_count = 0


def evaluate_tracking(gt_results, pred_results, distance_threshold=2.0):
    """
    评估跟踪结果的便捷函数
    
    Args:
        gt_results: 真值结果列表
        pred_results: 预测结果列表
        distance_threshold: 匹配距离阈值
    
    Returns:
        dict: 评估结果
    """
    metrics = TrackingMetrics(distance_threshold=distance_threshold)
    
    for frame_id, (gt, pred) in enumerate(zip(gt_results, pred_results)):
        metrics.update(
            frame_id=frame_id,
            gt_ids=gt['track_ids'],
            gt_boxes=gt['boxes_3d'],
            pred_ids=pred['track_ids'],
            pred_boxes=pred['boxes_3d']
        )
    
    return metrics.compute()


def evaluate_trajectory(gt_results, pred_results):
    """
    评估轨迹预测结果的便捷函数
    
    Args:
        gt_results: 真值结果列表
        pred_results: 预测结果列表
    
    Returns:
        dict: 评估结果
    """
    metrics = TrajectoryMetrics()
    
    for gt, pred in zip(gt_results, pred_results):
        if 'trajectories' in gt and 'trajectories' in pred:
            metrics.update(
                pred_traj=pred['trajectories'],
                gt_traj=gt['trajectories'],
                valid_mask=gt.get('valid_mask', None)
            )
    
    return metrics.compute()
