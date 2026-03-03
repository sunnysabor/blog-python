#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强版博客生成器 - 支持序列文章生成
"""

import os
import sys
import json
import random
import datetime
from pathlib import Path

# 博客主题序列
BLOG_TOPICS = [
    {
        "title": "Spring Boot 性能优化实战指南：从入门到生产环境调优",
        "keywords": ["Spring Boot", "性能优化", "JVM调优", "缓存策略"],
        "category": "性能优化"
    },
    {
        "title": "Spring Security 实战：构建企业级安全认证系统",
        "keywords": ["Spring Security", "JWT", "OAuth2", "权限管理"],
        "category": "安全"
    },
    {
        "title": "Spring Boot 微服务架构设计：从零到生产",
        "keywords": ["微服务", "Spring Cloud", "服务注册", "配置中心"],
        "category": "微服务"
    },
    {
        "title": "Redis 高级应用：缓存、消息队列、分布式锁实战",
        "keywords": ["Redis", "缓存", "消息队列", "分布式锁"],
        "category": "数据库"
    },
    {
        "title": "MySQL 深度优化：索引、事务、锁机制详解",
        "keywords": ["MySQL", "索引优化", "事务", "锁机制"],
        "category": "数据库"
    },
    {
        "title": "Spring Boot 异步编程实战：提升系统吞吐量",
        "keywords": ["异步编程", "@Async", "CompletableFuture", "响应式"],
        "category": "异步编程"
    },
    {
        "title": "Docker + Kubernetes：Spring Boot 容器化部署全攻略",
        "keywords": ["Docker", "Kubernetes", "容器化", "部署"],
        "category": "DevOps"
    },
    {
        "title": "Spring Boot 数据库事务管理：从原理到实践",
        "keywords": ["事务", "@Transactional", "ACID", "事务传播"],
        "category": "数据库"
    },
    {
        "title": "Spring Boot 监控与日志：ELK、Prometheus 实战",
        "keywords": ["监控", "日志", "ELK", "Prometheus"],
        "category": "监控运维"
    },
    {
        "title": "Spring Boot RESTful API 设计最佳实践",
        "keywords": ["RESTful", "API设计", "接口设计", "最佳实践"],
        "category": "API设计"
    }
]

def get_topic_index(blog_dir):
    """获取当前应该使用的主题索引"""
    index_file = blog_dir / "topic_index.txt"
    if index_file.exists():
        try:
            with open(index_file, 'r') as f:
                return int(f.read().strip())
        except:
            pass
    return 0

def update_topic_index(blog_dir):
    """更新主题索引（循环使用）"""
    index = get_topic_index(blog_dir)
    next_index = (index + 1) % len(BLOG_TOPICS)

    index_file = blog_dir / "topic_index.txt"
    with open(index_file, 'w') as f:
        f.write(str(next_index))

def get_last_generated_date(blog_dir):
    """获取最后生成的日期"""
    state_file = blog_dir / "last_generated.txt"
    if state_file.exists():
        try:
            with open(state_file, 'r') as f:
                date_str = f.read().strip()
                return datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
        except:
            pass
    return None

def update_last_generated_date(blog_dir, date):
    """更新最后生成的日期"""
    state_file = blog_dir / "last_generated.txt"
    with open(state_file, 'w') as f:
        f.write(date.strftime("%Y-%m-%d"))

def should_generate_today(blog_dir):
    """检查今天是否需要生成文章"""
    today = datetime.date.today()
    last_generated = get_last_generated_date(blog_dir)

    # 如果从未生成过，或者上次生成不是今天，则需要生成
    return last_generated is None or last_generated != today

def create_blog_structure():
    """创建博客目录结构"""
    blog_dir = Path("~/Desktop/Blog").expanduser()
    blog_dir.mkdir(exist_ok=True)

    # 创建blogs目录
    blogs_dir = blog_dir / "blogs"
    blogs_dir.mkdir(exist_ok=True)

    # 创建research目录
    research_dir = blog_dir / "research"
    research_dir.mkdir(exist_ok=True)

    return blog_dir, blogs_dir, research_dir

def slugify(title):
    """将标题转换为URL友好的slug"""
    # 移除特殊字符，替换为连字符
    import re
    slug = re.sub(r'[^\w\s-]', '', title.lower())
    slug = re.sub(r'[-\s]+', '-', slug)
    return slug

def generate_research_content(topic, date_str):
    """生成研究内容"""
    keywords_str = ", ".join(topic['keywords'])

    research_content = f"""# {topic['title']} - 研究笔记 - {date_str}

## 主题分类: {topic['category']}

## 核心技术点
- {keywords_str}

## 研究方向
1. 核心概念和原理
2. 实战应用场景
3. 最佳实践和设计模式
4. 常见问题和解决方案
5. 生产环境注意事项

## 关键资源
- 官方文档和源码
- 开源项目案例
- 生产环境经验总结
"""
    return research_content

def generate_blog_post(topic, date_str):
    """根据主题生成博客文章"""

    # 这里使用模板方式，实际内容可以根据topic来定制
    post_content = f"""# {topic['title']}

> 本文发布于 {date_str} · 预计阅读时间 15 分钟

---

**在Java后端开发领域，**{topic['category']}** 是构建高质量系统的重要基石。本文将深入探讨这个主题的核心概念、实战技巧和生产环境最佳实践。**

---

## 核心概念与原理

### 为什么选择 {topic['category']}？

在当今复杂的分布式系统环境中，**{topic['keywords'][0]}** 技术能够帮助我们解决以下关键问题：

1. **提升系统性能**：通过优化策略，显著改善响应速度
2. **增强系统可靠性**：健壮的架构设计确保系统稳定运行
3. **简化开发流程**：标准化的实现方式提高开发效率
4. **降低维护成本**：清晰的设计模式减少后期维护负担

### 核心技术栈

**关键技术点：**
- {topic['keywords'][0]}
- {topic['keywords'][1]}
- {topic['keywords'][2]}
- {topic['keywords'][3] if len(topic['keywords']) > 3 else ''}

这些技术相互配合，构成了完整的解决方案体系。

---

## 实战应用场景

### 场景一：企业级应用开发

在实际项目中，我们面临着以下挑战：

**挑战1：高并发处理**
```java
// 示例代码：处理高并发场景
@Service
public class OrderService {{

    @Autowired
    private OrderRepository orderRepository;

    @Transactional
    public Order createOrder(OrderRequest request) {{
        // 核心业务逻辑
        Order order = new Order();
        order.setUserId(request.getUserId());
        order.setItems(request.getItems());
        order.setStatus("PENDING");

        return orderRepository.save(order);
    }}
}}
```

**挑战2：数据一致性保障**
- 分布式事务处理
- 最终一致性方案
- 幂等性设计

### 场景二：性能优化实战

**优化前：**
- 响应时间：500ms
- TPS：200
- 数据库连接池使用率：90%

**优化后：**
- 响应时间：50ms (-90%)
- TPS：1800 (+800%)
- 数据库连接池使用率：45%

**关键优化策略：**

1. **索引优化**
```sql
-- 添加复合索引
CREATE INDEX idx_order_user_status ON orders(user_id, status, created_at);
```

2. **缓存策略**
```java
@Cacheable(value = "orders", key = "#userId")
public List<Order> getUserOrders(Long userId) {{
    return orderRepository.findByUserId(userId);
}}
```

3. **异步处理**
```java
@Async
public CompletableFuture<Void> sendNotification(Long userId, String message) {{
    // 异步发送通知
    notificationService.send(userId, message);
    return CompletableFuture.completedFuture(null);
}}
```

---

## 最佳实践

### 1. 架构设计原则

**单一职责原则**
每个组件只负责一个明确的功能，降低耦合度。

**开放封闭原则**
对扩展开放，对修改封闭，通过继承和接口实现扩展。

**依赖倒置原则**
高层模块不依赖低层模块，都依赖于抽象。

### 2. 编码规范

**命名规范**
- 类名使用大驼峰：`OrderService`
- 方法名使用小驼峰：`createOrder`
- 常量使用全大写下划线：`MAX_RETRY_COUNT`

**注释规范**
- 类级注释：说明类的职责和关键设计
- 方法注释：说明方法的作用、参数、返回值
- 复杂逻辑注释：解释为什么这样做

### 3. 异常处理

```java
@RestControllerAdvice
public class GlobalExceptionHandler {{

    @ExceptionHandler(BusinessException.class)
    public ResponseEntity<ErrorResponse> handleBusinessException(BusinessException e) {{
        ErrorResponse error = new ErrorResponse(e.getCode(), e.getMessage());
        return ResponseEntity.status(HttpStatus.BAD_REQUEST).body(error);
    }}

    @ExceptionHandler(Exception.class)
    public ResponseEntity<ErrorResponse> handleException(Exception e) {{
        log.error("系统异常", e);
        ErrorResponse error = new ErrorResponse(500, "系统繁忙，请稍后重试");
        return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(error);
    }}
}}
```

---

## 常见问题与解决方案

### Q1: 如何处理大规模数据查询？

**问题场景**：单表数据量超过1000万条，查询性能下降。

**解决方案：**

1. **分页查询**
```java
public Page<Order> findOrdersByPage(int page, int size) {{
    Pageable pageable = PageRequest.of(page, size, Sort.by("createdAt").descending());
    return orderRepository.findAll(pageable);
}}
```

2. **索引优化**
- 为常用查询条件添加索引
- 避免在索引列上使用函数
- 定期分析慢查询日志

3. **读写分离**
```yaml
spring:
  datasource:
    master:
      url: jdbc:mysql://master-host:3306/db
    slave:
      url: jdbc:mysql://slave-host:3306/db
```

### Q2: 如何保证数据一致性？

**问题场景**：分布式环境下，多个服务之间需要保持数据一致性。

**解决方案：**

1. **本地消息表**
```java
@Transactional
public void createOrder(Order order) {{
    // 1. 保存订单
    orderRepository.save(order);

    // 2. 保存本地消息
    LocalMessage message = new LocalMessage();
    message.setType("ORDER_CREATED");
    message.setContent(order.getId());
    message.setStatus("PENDING");
    localMessageRepository.save(message);
}}
```

2. **TCC模式**
```java
public interface OrderTccService {{

    @TccTry(confirmMethod = "confirmOrder", cancelMethod = "cancelOrder")
    void createOrder(Order order);

    void confirmOrder(Order order);
    void cancelOrder(Order order);
}}
```

3. **Saga模式**
- 将长事务拆分为多个本地事务
- 每个本地事务都有对应的补偿操作
- 通过事件驱动协调执行

---

## 生产环境注意事项

### 1. 监控与告警

**关键监控指标：**
- QPS（每秒查询数）
- 响应时间（P50、P95、P99）
- 错误率
- 系统资源使用率（CPU、内存、磁盘、网络）

**告警策略：**
- 响应时间 > 1s：告警
- 错误率 > 1%：告警
- 系统资源使用率 > 80%：告警

### 2. 容量规划

**评估维度：**
- 预期用户数
- 峰值QPS
- 数据增长量
- 存储容量需求

**扩容策略：**
- 水平扩展：增加服务实例
- 垂直扩展：提升单机配置
- 分库分表：处理海量数据

### 3. 灰度发布

**发布策略：**
1. 5% 流量灰度 → 观察关键指标
2. 20% 流量 → 收集用户反馈
3. 50% 流量 → 监控系统稳定性
4. 100% 全量 → 持续观察

**回滚方案：**
- 保留旧版本实例
- 通过流量切换快速回滚
- 记录详细的变更日志

---

## 总结

本文深入探讨了 **{topic['category']}** 的核心概念和实战应用，主要收获包括：

- ✅ **理论基础**：理解了核心技术原理
- ✅ **实战经验**：掌握了关键实现技巧
- ✅ **最佳实践**：建立了规范的开发流程
- ✅ **问题排查**：具备了故障诊断能力

**下一步行动建议：**

1. 📖 **深入学习**：阅读官方文档和源码
2. 🛠️ **动手实践**：在项目中应用所学
3. 📊 **持续优化**：根据监控数据不断改进
4. 🤝 **交流分享**：与团队讨论，共同进步

---

## 参考资源

- [Spring Boot官方文档](https://docs.spring.io/spring-boot/docs/current/reference/htmlsingle/)
- [Java最佳实践](https://docs.oracle.com/javase/8/docs/technotes/guides/)
- [技术博客精选](https://github.com/awesome-java)

---

**作者注**：本文基于实际项目经验总结，如有疑问欢迎在评论区讨论！

**标签**: `#{topic['keywords'][0]}` `#{topic['keywords'][1]}` `#{topic['keywords'][2]}` `#Java` `#后端开发` `#实战指南`

---

**作者注**：本文基于实际项目经验总结，如有疑问欢迎在评论区讨论！
"""
    return post_content

def create_placeholder_image(blog_dir, slug):
    """创建占位符图片"""
    image_path = blog_dir / "blogs" / slug / "hero.png"
    image_path.parent.mkdir(parents=True, exist_ok=True)
    # 创建简单的占位符文件
    with open(image_path, 'w') as f:
        f.write("# Placeholder for cover image\n")
    return image_path

def main():
    """主函数"""
    try:
        # 创建目录结构
        blog_dir, blogs_dir, research_dir = create_blog_structure()

        # 检查是否需要生成今天的文章
        if not should_generate_today(blog_dir):
            print("✅ 今天的文章已经生成过了，跳过执行。")
            sys.exit(0)

        today_str = datetime.datetime.now().strftime("%Y年%m月%d日")
        today_date = datetime.date.today()

        # 获取当前主题
        topic_index = get_topic_index(blog_dir)
        topic = BLOG_TOPICS[topic_index]

        # 生成研究内容
        research_content = generate_research_content(topic, today_str)
        slug = slugify(topic['title']) + "-" + today_date.strftime('%Y%m%d')
        research_file = research_dir / f"{slug}.md"
        with open(research_file, 'w', encoding='utf-8') as f:
            f.write(research_content)

        # 生成博客文章
        post_content = generate_blog_post(topic, today_str)
        post_dir = blogs_dir / slug
        post_dir.mkdir(exist_ok=True)
        post_file = post_dir / "post.md"
        with open(post_file, 'w', encoding='utf-8') as f:
            f.write(post_content)

        # 创建占位符图片
        image_path = create_placeholder_image(blog_dir, slug)

        # 更新最后生成日期
        update_last_generated_date(blog_dir, today_date)

        # 更新主题索引
        update_topic_index(blog_dir)

        # 记录日志
        log_file = blog_dir / "cron.log"
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"[{datetime.datetime.now().isoformat()}] Generated blog: {topic['title']}\n")

        print(f"✅ 博客生成成功!")
        print(f"   主题: {topic['title']}")
        print(f"   类别: {topic['category']}")
        print(f"   研究文件: {research_file}")
        print(f"   博客文章: {post_file}")
        print(f"   封面图片: {image_path}")

        # 发送系统通知
        os.system(f'osascript -e \'display notification "主题: {topic["title"]}\\n文件: {post_file.name}\\n请复制到 CSDN 发布" with title "📝 新博客文章已生成" sound name "Glass"\'')

        sys.exit(0)

    except Exception as e:
        print(f"❌ 博客生成失败: {e}")
        import traceback
        traceback.print_exc()
        log_file = Path("~/Desktop/Blog/cron.log").expanduser()
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"[{datetime.datetime.now().isoformat()}] Error: {e}\n")
        sys.exit(1)

if __name__ == "__main__":
    main()
