#!/bin/bash

# 博客生成模式切换脚本

BLOG_DIR="$HOME/Desktop/Blog"
MODE_FILE="$BLOG_DIR/mode.txt"

cd "$BLOG_DIR"

case "$1" in
    hotspot|hot)
        echo "🔥 切换到热点驱动模式"
        echo "hotspot" > "$MODE_FILE"
        echo "✅ 以后的博客文章将基于最新的技术新闻热点生成"
        ;;

    sequence|seq)
        echo "🔄 切换到主题序列模式"
        echo "sequence" > "$MODE_FILE"
        echo "✅ 以后的博客文章将按照预定义的主题序列生成"
        ;;

    status|info)
        if [ -f "$MODE_FILE" ]; then
            MODE=$(cat "$MODE_FILE")
            echo "📝 当前模式: $MODE"
            if [ "$MODE" = "hotspot" ]; then
                echo "🔥 热点驱动 - 基于新闻热点生成文章"
            else
                echo "🔄 主题序列 - 按照固定主题轮换"
            fi
        else
            echo "📝 当前模式: sequence (默认)"
        fi
        ;;

    *)
        echo "用法: $0 {hotspot|sequence|status}"
        echo ""
        echo "选项:"
        echo "  hotspot, hot  - 切换到热点驱动模式（基于新闻）"
        echo "  sequence, seq - 切换到主题序列模式（固定主题）"
        echo "  status, info - 查看当前模式"
        echo ""
        echo "示例:"
        echo "  $0 hotspot    # 使用热点驱动模式"
        echo "  $0 sequence   # 使用主题序列模式"
        echo "  $0 status     # 查看当前模式"
        exit 1
        ;;
esac
