#!/usr/bin/env bash

# BEVFusion 端到端多任务感知系统 - 分布式训练脚本
# 使用方法: bash tools/dist_train.sh configs/xxx.yaml 4 [其他参数]

set -e

CONFIG=$1
GPUS=$2
PORT=${PORT:-29500}

if [ -z "$CONFIG" ]; then
    echo "错误: 未指定配置文件"
    echo "使用方法: bash tools/dist_train.sh CONFIG GPUS [其他参数]"
    echo "示例: bash tools/dist_train.sh configs/nuscenes/det/bevfusion-e2e-perception.yaml 4"
    exit 1
fi

if [ -z "$GPUS" ]; then
    echo "错误: 未指定GPU数量"
    echo "使用方法: bash tools/dist_train.sh CONFIG GPUS [其他参数]"
    exit 1
fi

echo "========================================"
echo "  BEVFusion 分布式训练"
echo "========================================"
echo "配置文件: $CONFIG"
echo "GPU数量: $GPUS"
echo "端口: $PORT"
echo "========================================"
echo ""

PYTHONPATH="$(dirname $0)/..":$PYTHONPATH \
python -m torch.distributed.launch \
    --nproc_per_node=$GPUS \
    --master_port=$PORT \
    $(dirname "$0")/train.py \
    $CONFIG \
    --launcher pytorch ${@:3}

echo ""
echo "✅ 训练完成！"
