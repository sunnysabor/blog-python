#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
新闻热点分析器 - 抓取技术新闻并生成博客话题
"""

import json
import datetime
from pathlib import Path

# 新闻源配置
NEWS_SOURCES = [
    {
        "name": "InfoQ",
        "url": "https://www.infoq.cn",
        "fetch_enabled": True
    },
    {
        "name": "掘金",
        "url": "https://juejin.cn",
        "fetch_enabled": False  # 暂时禁用，因为可能需要登录
    },
    {
        "name": "CSDN",
        "url": "https://www.csdn.net",
        "fetch_enabled": False
    }
]

# 热点关键词映射 - 将热点映射到Java/Spring Boot相关主题
TOPIC_MAPPING = {
    "AI": {
        "keywords": ["AI", "人工智能", "大模型", "LLM", "GPT", "Qwen", "通义", "Agent", "智能体"],
        "related_topics": [
            "AI在Java后端中的应用实践",
            "大模型集成到Spring Boot应用",
            "Java应用中的机器学习推理优化",
            "智能客服系统：Spring Boot + AI实战"
        ]
    },
    "Docker": {
        "keywords": ["Docker", "容器", "Kubernetes", "K8s", "部署", "DevOps"],
        "related_topics": [
            "Spring Boot 容器化部署全攻略",
            "Kubernetes 部署 Spring Boot 微服务实战",
            "Docker Compose 搭建 Java 开发环境",
            "生产环境容器化最佳实践"
        ]
    },
    "Cloud": {
        "keywords": ["云", "Cloud", "Azure", "AWS", "阿里云", "腾讯云", "云原生"],
        "related_topics": [
            "Spring Boot 云原生架构设计",
            "多云环境下的 Spring Boot 部署策略",
            "云数据库集成实战",
            "Serverless 架构下的 Java 开发"
        ]
    },
    "Performance": {
        "keywords": ["性能", "优化", "调优", "TensorRT", "推理", "加速"],
        "related_topics": [
            "Spring Boot 高性能架构设计",
            "JVM 深度调优实战指南",
            "数据库连接池优化策略",
            "响应式编程提升系统性能"
        ]
    },
    "Security": {
        "keywords": ["安全", "漏洞", "攻击", "加密", "认证", "权限"],
        "related_topics": [
            "Spring Security 实战指南",
            "Java 应用安全加固方案",
            "OAuth2 + JWT 认证系统构建",
            "API 安全最佳实践"
        ]
    },
    "Database": {
        "keywords": ["数据库", "SQL", "NoSQL", "Redis", "MySQL", "MongoDB", "PostgreSQL"],
        "related_topics": [
            "Spring Data JPA 深度应用",
            "Redis 在 Java 应用中的高级用法",
            "MySQL 性能优化实战",
            "分布式事务处理方案"
        ]
    },
    "Architecture": {
        "keywords": ["架构", "微服务", "分布式", "设计模式", "DDD"],
        "related_topics": [
            "Spring Boot 微服务架构设计",
            "领域驱动设计（DDD）实战",
            "分布式系统设计模式",
            "高可用架构设计方案"
        ]
    }
}

def load_news_history():
    """加载新闻历史记录"""
    history_file = Path("~/Desktop/Blog/news_history.json").expanduser()
    if history_file.exists():
        try:
            with open(history_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    return []

def save_news_history(history):
    """保存新闻历史"""
    history_file = Path("~/Desktop/Blog/news_history.json").expanduser()
    with open(history_file, 'w', encoding='utf-8') as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

def analyze_news_title(title):
    """分析新闻标题，匹配相关主题"""
    title_lower = title.lower()

    matched_categories = []

    for category, config in TOPIC_MAPPING.items():
        for keyword in config["keywords"]:
            if keyword.lower() in title_lower:
                matched_categories.append(category)
                break  # 同一个类别只匹配一次

    return matched_categories

def extract_hot_topics(news_list):
    """从新闻列表中提取热门话题"""
    category_count = {}

    for news in news_list:
        title = news.get('title', '')
        categories = analyze_news_title(title)

        for category in categories:
            if category not in category_count:
                category_count[category] = {
                    "count": 0,
                    "news": []
                }
            category_count[category]["count"] += 1
            category_count[category]["news"].append(title)

    # 按出现频率排序
    sorted_categories = sorted(
        category_count.items(),
        key=lambda x: x[1]["count"],
        reverse=True
    )

    return sorted_categories

def generate_blog_topic_from_hotspot(category, news_titles):
    """根据热点类别生成博客话题"""
    if category not in TOPIC_MAPPING:
        return None

    related_topics = TOPIC_MAPPING[category]["related_topics"]

    # 简单的轮换策略（可以根据历史记录改进）
    today = datetime.date.today().day
    topic_index = today % len(related_topics)

    return {
        "category": category,
        "topic": related_topics[topic_index],
        "related_news": news_titles[:3],  # 相关的新闻标题（最多3条）
        "generated_at": datetime.datetime.now().isoformat()
    }

def main():
    """主函数 - 演示新闻分析流程"""

    # 这里模拟新闻数据（实际应该从 web_fetch 获取）
    sample_news = [
        {"title": "通义实验室发布支持自然语言指令的语音双模型", "source": "InfoQ"},
        {"title": "火山引擎空间视频技术支撑2026年总台春晚3D数字分身", "source": "InfoQ"},
        {"title": "AgentScope开源个人AI助理CoPaw，支持本地部署与多平台连接", "source": "InfoQ"},
        {"title": "阿里云开源桌面Agent工具CoPaw，支持多模型与模块化扩展", "source": "InfoQ"},
        {"title": "PyTorch 生态系统新增 Kubernetes 机器学习支持项目 Kubetorch", "source": "InfoQ"},
        {"title": "PyTorch介绍NVIDIA TensorRT LLM AutoDeploy，旨在简化模型推理优化", "source": "InfoQ"},
        {"title": "微软演示通过浏览器版 VS Code 连接并部署应用到 Azure", "source": "InfoQ"},
        {"title": "AWS宣布扩大与OpenAI的战略合作伙伴关系", "source": "InfoQ"},
        {"title": "阿里巴巴扩展Qwen3.5模型家族，新增三款模型", "source": "InfoQ"},
        {"title": "NVIDIA AI预告GTC大会5场AI体育应用相关会议", "source": "InfoQ"}
    ]

    print("=" * 60)
    print("📰 新闻热点分析器")
    print("=" * 60)

    # 提取热点
    hot_topics = extract_hot_topics(sample_news)

    print(f"\n🔥 检测到 {len(hot_topics)} 个热点类别:\n")

    for category, data in hot_topics:
        print(f"  • {category} ({data['count']} 条相关新闻)")
        for news in data['news'][:2]:
            print(f"    - {news}")

    # 生成博客话题
    print(f"\n📝 基于热点生成的博客话题:\n")

    for category, data in hot_topics[:3]:  # 只取前3个热点
        blog_topic = generate_blog_topic_from_hotspot(category, data['news'])
        if blog_topic:
            print(f"  主题: {blog_topic['topic']}")
            print(f"  类别: {blog_topic['category']}")
            print(f"  相关新闻: {blog_topic['related_news'][0]}")
            print()

    return hot_topics

if __name__ == "__main__":
    main()
