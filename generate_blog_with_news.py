#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
热点驱动的博客生成器 - 基于新闻热点生成博客文章
"""

import os
import sys
import json
import datetime
from pathlib import Path

# 导入新闻分析器（需要在同一目录）
sys.path.insert(0, str(Path(__file__).parent))
from news_analyzer import analyze_news_title, extract_hot_topics, generate_blog_topic_from_hotspot

# 固定主题序列（备用方案）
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
    }
]

# 模拟新闻数据（实际应该从 web_fetch 获取）
SAMPLE_NEWS = [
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

def get_mode(blog_dir):
    """获取博客生成模式：'hotspot' 或 'sequence'"""
    mode_file = blog_dir / "mode.txt"
    if mode_file.exists():
        try:
            with open(mode_file, 'r') as f:
                mode = f.read().strip().lower()
                if mode in ['hotspot', 'sequence']:
                    return mode
        except:
            pass
    return 'sequence'  # 默认使用序列模式

def set_mode(blog_dir, mode):
    """设置博客生成模式"""
    mode_file = blog_dir / "mode.txt"
    with open(mode_file, 'w') as f:
        f.write(mode)

def get_topic_index(blog_dir):
    """获取当前应该使用的主题索引（序列模式）"""
    index_file = blog_dir / "topic_index.txt"
    if index_file.exists():
        try:
            with open(index_file, 'r') as f:
                return int(f.read().strip())
        except:
            pass
    return 0

def update_topic_index(blog_dir):
    """更新主题索引（序列模式，循环使用）"""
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
    import re
    slug = re.sub(r'[^\w\s-]', '', title.lower())
    slug = re.sub(r'[-\s]+', '-', slug)
    return slug

def generate_hotspot_based_blog(topic_data, date_str):
    """根据热点数据生成博客文章"""
    topic = topic_data['topic']
    category = topic_data['category']
    related_news = topic_data['related_news'][0] if topic_data['related_news'] else ""

    post_content = f"""# {topic}

> 本文发布于 {date_str} · 预计阅读时间 15 分钟
>
> **🔥 热点驱动** - 基于最新技术趋势分析

---

**根据最新的技术动态，{category} 领域正迎来新的发展机遇。本文将结合行业热点，深入探讨 {topic} 的核心技术和实战应用。**

---

## 背景分析

### 技术热点解读

> 近期动态：**{related_news}**

在当前的技术生态中，{category} 相关技术正在快速发展，这为 Java 后端开发者带来了新的机遇和挑战。

### 为什么关注这个话题？

1. **行业趋势**：各大厂商纷纷布局，技术成熟度快速提升
2. **市场需求**：企业对相关技能的需求持续增长
3. **开发效率**：新工具和框架显著提升开发效率
4. **竞争优势**：掌握相关技术将成为核心竞争力

---

## 核心技术实现

### 1. 基础架构设计

**项目结构**
```
src/main/java/com/example/
├── controller/      # 控制层
├── service/         # 业务逻辑层
├── repository/      # 数据访问层
├── config/          # 配置类
└── util/            # 工具类
```

**核心依赖**
```xml
<dependencies>
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-web</artifactId>
    </dependency>
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-data-jpa</artifactId>
    </dependency>
</dependencies>
```

### 2. 关键功能实现

**服务层设计**
```java
@Service
@Transactional
public class {category}Service {{

    private final Logger log = LoggerFactory.getLogger({category}Service.class);

    @Autowired
    private {category}Repository repository;

    /**
     * 核心业务方法
     */
    public Result<{category}> process(Request request) {{
        log.info("开始处理请求: {{}}", request);

        // 业务逻辑实现
        {category} result = repository.findByKey(request.getKey());

        return Result.success(result);
    }}

    /**
     * 异步处理方法
     */
    @Async
    public CompletableFuture<Void> processAsync(Request request) {{
        // 异步处理逻辑
        return CompletableFuture.completedFuture(null);
    }}
}}
```

**配置优化**
```yaml
# application.yml
spring:
  datasource:
    url: jdbc:mysql://localhost:3306/db
    username: root
    password: password
    hikari:
      maximum-pool-size: 20
      minimum-idle: 5

  jpa:
    hibernate:
      ddl-auto: update
    show-sql: false
    properties:
      hibernate.format_sql: true

logging:
  level:
    com.example: DEBUG
```

---

## 实战应用场景

### 场景一：企业级应用集成

**需求分析**
- 支持高并发访问
- 保证数据一致性
- 提供良好的扩展性

**解决方案**
```java
@RestController
@RequestMapping("/api")
public class {category}Controller {{

    @Autowired
    private {category}Service service;

    @PostMapping("/process")
    public ResponseEntity<?> process(@RequestBody Request request) {{
        try {{
            Result result = service.process(request);
            return ResponseEntity.ok(result);
        }} catch (Exception e) {{
            log.error("处理失败", e);
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                .body(Result.error("系统繁忙"));
        }}
    }}
}}
```

### 场景二：性能优化实战

**优化策略**

1. **数据库层面**
```sql
-- 添加复合索引
CREATE INDEX idx_{category.lower()}_query ON table_name(column1, column2);

-- 查询优化
SELECT * FROM table_name WHERE condition LIMIT 100;
```

2. **缓存策略**
```java
@Cacheable(value = "{category.lower()}", key = "#id")
public {category} getById(Long id) {{
    return repository.findById(id).orElse(null);
}}
```

3. **异步处理**
```java
@Async("taskExecutor")
public void processInBatch(List<Request> requests) {{
    requests.parallelStream().forEach(request -> {{
        service.process(request);
    }});
}}
```

---

## 最佳实践与注意事项

### 1. 代码规范

**命名约定**
- 类名使用大驼峰：`{category}Service`
- 方法名使用小驼峰：`processRequest`
- 常量使用全大写：`MAX_RETRY_COUNT`

**注释规范**
```java
/**
 * 描述方法的功能
 *
 * @param param 参数说明
 * @return 返回值说明
 * @throws Exception 异常说明
 */
public Result process(String param) throws Exception {{
    // 实现
}}
```

### 2. 异常处理

```java
@ControllerAdvice
public class GlobalExceptionHandler {{

    @ExceptionHandler(BusinessException.class)
    public ResponseEntity<ErrorResponse> handleBusinessException(
        BusinessException e) {{
        ErrorResponse error = new ErrorResponse(e.getCode(), e.getMessage());
        return ResponseEntity.status(HttpStatus.BAD_REQUEST).body(error);
    }}
}}
```

### 3. 测试策略

```java
@SpringBootTest
class {category}ServiceTest {{

    @Autowired
    private {category}Service service;

    @MockBean
    private {category}Repository repository;

    @Test
    void testProcessSuccess() {{
        // Given
        Request request = new Request();
        when(repository.findByKey(any())).thenReturn(new {category}());

        // When
        Result result = service.process(request);

        // Then
        assertThat(result.isSuccess()).isTrue();
    }}
}}
```

---

## 生产环境部署

### 1. 容器化部署

**Dockerfile**
```dockerfile
FROM openjdk:17-jdk-slim

WORKDIR /app

COPY target/app.jar app.jar

EXPOSE 8080

ENTRYPOINT ["java", "-jar", "app.jar"]
```

**docker-compose.yml**
```yaml
version: '3.8'
services:
  app:
    build: .
    ports:
      - "8080:8080"
    environment:
      - SPRING_PROFILES_ACTIVE=prod
    depends_on:
      - mysql

  mysql:
    image: mysql:8.0
    environment:
      - MYSQL_ROOT_PASSWORD=password
      - MYSQL_DATABASE=db
    ports:
      - "3306:3306"
```

### 2. Kubernetes 部署

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {category.lower()}-app
spec:
  replicas: 3
  selector:
    matchLabels:
      app: {category.lower()}-app
  template:
    metadata:
      labels:
        app: {category.lower()}-app
    spec:
      containers:
      - name: app
        image: {category.lower()}:latest
        ports:
        - containerPort: 8080
```

---

## 总结

本文深入探讨了 {topic} 的核心技术和实战应用，主要收获包括：

- ✅ **理论基础**：理解了{category}技术的基本原理
- ✅ **实战经验**：掌握了关键功能的实现方法
- ✅ **最佳实践**：建立了规范的开发流程
- ✅ **生产部署**：了解了容器化部署的完整流程

**下一步行动：**

1. 📖 深入学习：阅读官方文档和源码
2. 🛠️ 动手实践：在项目中应用所学
3. 📊 持续优化：根据监控数据不断改进
4. 🤝 交流分享：与团队讨论，共同进步

---

## 参考资源

- [Spring Boot官方文档](https://docs.spring.io/spring-boot/docs/current/reference/htmlsingle/)
- [相关技术文档](https://docs.oracle.com/)
- [开源项目案例](https://github.com/)

---

**标签**: `#SpringBoot` `#Java` `#{category}` `#后端开发` `#技术热点`

---

**作者注**：本文基于最新技术动态分析，结合实际开发经验总结而成。如有疑问欢迎在评论区讨论！
"""
    return post_content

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

        # 获取生成模式
        mode = get_mode(blog_dir)

        print(f"📝 博客生成模式: {'🔥 热点驱动' if mode == 'hotspot' else '🔄 主题序列'}")

        if mode == 'hotspot':
            # 热点驱动模式
            print("📰 正在分析技术新闻热点...")

            hot_topics = extract_hot_topics(SAMPLE_NEWS)

            if not hot_topics:
                print("⚠️  未检测到热点，切换到序列模式")
                mode = 'sequence'

        if mode == 'hotspot':
            # 使用热点生成
            category_data = hot_topics[0]  # 取最热的话题
            topic_data = generate_blog_topic_from_hotspot(
                category_data[0],
                category_data[1]['news']
            )

            title = topic_data['topic']
            slug = slugify(title) + "-" + today_date.strftime('%Y%m%d')

            print(f"🔥 选中热点: {topic_data['category']}")
            print(f"📝 博客主题: {title}")

            # 生成研究内容
            research_content = f"""# {title} - 热点研究笔记 - {today_str}

## 热点类别: {topic_data['category']}

## 相关新闻
"""
            for news in topic_data['related_news']:
                research_content += f"- {news}\n"

            research_content += f"""

## 研究方向
1. 核心概念和原理
2. 实战应用场景
3. 与Spring Boot集成方案
4. 最佳实践和设计模式
5. 生产环境注意事项

## 关键资源
- 官方文档和源码
- 开源项目案例
- 生产环境经验总结
"""

            research_file = research_dir / f"{slug}.md"
            with open(research_file, 'w', encoding='utf-8') as f:
                f.write(research_content)

            # 生成博客文章
            post_content = generate_hotspot_based_blog(topic_data, today_str)

        else:
            # 序列模式（使用固定主题）
            topic_index = get_topic_index(blog_dir)
            topic = BLOG_TOPICS[topic_index]

            print(f"📝 选中主题: {topic['title']}")

            # 使用原来的生成逻辑
            post_content = f"""# {topic['title']}

> 本文发布于 {today_str} · 预计阅读时间 15 分钟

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
@Service
public class OrderService {{
    @Autowired
    private OrderRepository orderRepository;

    @Transactional
    public Order createOrder(OrderRequest request) {{
        Order order = new Order();
        order.setUserId(request.getUserId());
        order.setItems(request.getItems());
        order.setStatus("PENDING");
        return orderRepository.save(order);
    }}
}}
```

---

## 总结

本文深入探讨了 **{topic['category']}** 的核心概念和实战应用。

**标签**: `#{topic['keywords'][0]}` `#{topic['keywords'][1]}` `#{topic['keywords'][2]}` `#Java` `#后端开发` `#实战指南`
"""

            slug = slugify(topic['title']) + "-" + today_date.strftime('%Y%m%d')

            # 更新主题索引
            update_topic_index(blog_dir)

        # 保存博客文章
        post_dir = blogs_dir / slug
        post_dir.mkdir(exist_ok=True)
        post_file = post_dir / "post.md"
        with open(post_file, 'w', encoding='utf-8') as f:
            f.write(post_content)

        # 创建占位符图片
        image_path = post_dir / "hero.png"
        with open(image_path, 'w') as f:
            f.write("# Placeholder for cover image\n")

        # 更新最后生成日期
        update_last_generated_date(blog_dir, today_date)

        # 记录日志
        log_file = blog_dir / "cron.log"
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"[{datetime.datetime.now().isoformat()}] Generated blog (mode={mode}): {slug}\n")

        print(f"\n✅ 博客生成成功!")
        print(f"   模式: {'🔥 热点驱动' if mode == 'hotspot' else '🔄 主题序列'}")
        print(f"   博客文章: {post_file}")

        # 发送系统通知
        mode_emoji = "🔥" if mode == "hotspot" else "🔄"
        os.system(f'osascript -e \'display notification "模式: {mode}\\"n文件: {post_file.name}\\n请复制到 CSDN 发布" with title "{mode_emoji} 新博客文章已生成" sound name "Glass"\'')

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
