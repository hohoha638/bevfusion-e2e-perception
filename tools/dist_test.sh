#!/usr/bin/env bash

# BEVFusion 端到端多任务感知系统 - 分布式测试脚本
# 使用方法: bash tools/dist_test.sh configs/xxx.yaml checkpoint.pth 4 [其他参数]

set -e

CONFIG=$1
CHECKPOINT=$2
GPUS=$3
PORT=${PORT:-29500}

if [ -z "$CONFIG" ]; then
    echo "错误: 未指定配置文件"
    echo "使用方法: bash tools/dist_test.sh CONFIG CHECKPOINT GPUS [其他参数]"
    echo "示例: bash tools/dist_test.sh configs/nuscenes/det/bevfusion-e2e-perception.yaml checkpoint.pth 4 --eval bbox"
    exit 1
fi

if [ -z "$CHECKPOINT" ]; then
    echo "错误: 未指定checkpoint文件"
    echo "使用方法: bash tools/dist_test.sh CONFIG CHECKPOINT GPUS [其他参数]"
    exit 1
fi

if [ -z "$GPUS" ]; then
    echo "错误: 未指定GPU数量"
    echo "使用方法: bash tools/dist_test.sh CONFIG CHECKPOINT GPUS [其他参数]"
    exit 1
fi

echo "========================================"
echo "  BEVFusion 分布式测试"
echo "========================================"
echo "配置文件: $CONFIG"
echo "Checkpoint: $CHECKPOINT"
echo "GPU数量: $GPUS"
echo "端口: $PORT"
echo "========================================"
echo ""

PYTHONPATH="$(dirname $0)/..":$PYTHONPATH \
python -m torch.distributed.launch \
    --nproc_per_node=$GPUS \
    --master_port=$PORT \
    $(dirname "$0")/test.py \
    $CONFIG \
    $CHECKPOINT \
    --launcher pytorch ${@:4}

echo ""
echo "✅ 测试完成！"
