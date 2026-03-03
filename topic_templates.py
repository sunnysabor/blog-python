#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
真正的技术内容模板 - 针对不同类别提供实际可用的代码和方案
"""

TOPIC_TEMPLATES = {
    "AI": {
        "title": "AI在Java后端中的应用实战",
        "intro": "本文将详细介绍如何在Spring Boot应用中集成大语言模型，实现智能客服、AI助手等功能。我们将使用LangChain4j、OpenAI SDK等技术栈，提供完整的集成方案和代码示例。",
        "tech_stack": ["Spring Boot", "LangChain4j", "OpenAI API", "Qwen", "通义千问"],
        "key_points": [
            "使用LangChain4j集成大语言模型",
            "实现智能客服对话系统",
            "RAG（检索增强生成）应用",
            "AI服务调优与成本控制"
        ],
        "dependency": """
```xml
<!-- LangChain4j 核心依赖 -->
<dependency>
    <groupId>dev.langchain4j</groupId>
    <artifactId>langchain4j-open-ai</artifactId>
    <version>0.24.0</version>
</dependency>
<dependency>
    <groupId>dev.langchain4j</groupId>
    <artifactId>langchain4j-spring-boot-starter</artifactId>
    <version>0.24.0</version>
</dependency>
```
""",
        "config": """
```yaml
# application.yml
langchain4j:
  openai:
    chat-model:
      model-name: gpt-4
      temperature: 0.7
      max-tokens: 2000
      api-key: ${OPENAI_API_KEY}

# 或者使用通义千问
qwen:
  api-key: ${QWEN_API_KEY}
  model: qwen-plus
  temperature: 0.8
```
""",
        "code_example": """
```java
@Service
public class AIChatService {

    private final ChatLanguageModel chatModel;

    public AIChatService(ChatLanguageModel chatModel) {
        this.chatModel = chatModel;
    }

    /**
     * 智能客服对话
     */
    public String chat(String userMessage, List<Message> history) {
        // 构建对话历史
        List<ChatMessage> messages = history.stream()
            .map(msg -> UserMessage.from(msg.getContent()))
            .collect(Collectors.toList());

        // 添加当前用户消息
        messages.add(UserMessage.from(userMessage));

        // 调用大模型
        AiMessage response = chatModel.generate(messages).content();
        return response.text();
    }

    /**
     * RAG 检索增强生成
     */
    public String chatWithRAG(String question, List<Document> relevantDocs) {
        String context = relevantDocs.stream()
            .map(Document::text)
            .collect(Collectors.joining("\\n\\n"));

        String prompt = String.format("""
            基于以下上下文信息回答问题：

            上下文：
            %s

            问题：%s

            如果上下文中没有相关信息，请直接说明不知道。
            """, context, question);

        return chatModel.generate(prompt);
    }

    /**
     * 流式对话
     */
    public Flux<String> chatStream(String userMessage) {
        return Flux.create(emitter -> {
            TokenStream stream = chatModel.generate(userMessage);
            stream.onNext(token -> emitter.next(token))
                  .onComplete(response -> emitter.complete())
                  .onError(emitter::error);
        });
    }
}

@RestController
@RequestMapping("/api/ai")
public class AIController {

    @Autowired
    private AIChatService chatService;

    @PostMapping("/chat")
    public ResponseEntity<ChatResponse> chat(@RequestBody ChatRequest request) {
        String response = chatService.chat(request.getMessage(), request.getHistory());
        return ResponseEntity.ok(new ChatResponse(response));
    }

    @PostMapping(value = "/chat/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    public Flux<String> chatStream(@RequestBody ChatRequest request) {
        return chatService.chatStream(request.getMessage());
    }
}
```
""",
        "advanced": """
### 高级功能实现

#### 1. 智能路由 - 根据问题类型选择不同的模型

```java
@Service
public class SmartRouterService {

    @Autowired
    private ChatLanguageModel fastModel;  // 用于简单问题

    @Autowired
    private ChatLanguageModel accurateModel;  // 用于复杂问题

    public String routeAndChat(String question) {
        // 简单问题（如问候、简单查询）使用快速模型
        if (isSimpleQuestion(question)) {
            return fastModel.generate(question);
        }
        // 复杂问题（如代码生成、技术分析）使用精准模型
        return accurateModel.generate(question);
    }

    private boolean isSimpleQuestion(String question) {
        return question.length() < 100 &&
               !question.contains("代码") &&
               !question.contains("实现");
    }
}
```

#### 2. 成本优化 - 缓存和去重

```java
@Cacheable(value = "ai-responses", key = "#question")
public String chatWithCache(String question) {
    return chatModel.generate(question);
}
```

#### 3. Prompt 模板管理

```java
@Component
public class PromptTemplateManager {

    private final Map<String, String> templates = new HashMap<>();

    @PostConstruct
    public void init() {
        templates.put("code_review", """
            请审查以下Java代码，指出潜在问题：
            {code}

            审查要点：
            1. 性能问题
            2. 安全漏洞
            3. 最佳实践
            4. 改进建议
            """);

        templates.put("api_docs", """
            基于以下代码生成API文档：
            {code}

            文档应包含：
            - 接口描述
            - 请求参数
            - 响应格式
            - 错误码
            """);
    }

    public String render(String templateName, Map<String, String> params) {
        String template = templates.get(templateName);
        for (Map.Entry<String, String> entry : params.entrySet()) {
            template = template.replace("{" + entry.getKey() + "}", entry.getValue());
        }
        return template;
    }
}
```
"""
    },

    "Docker": {
        "title": "Spring Boot 应用容器化部署实战",
        "intro": "本文将详细介绍如何将Spring Boot应用容器化，包括Dockerfile编写、多阶段构建优化、Kubernetes部署等生产环境实践经验。",
        "tech_stack": ["Docker", "Kubernetes", "Helm", "Spring Boot", "JDK 17"],
        "key_points": [
            "编写高效的 Dockerfile",
            "多阶段构建优化镜像大小",
            "Kubernetes 部署配置",
            "滚动更新和回滚策略"
        ],
        "dependency": "",
        "config": """
```yaml
# Docker Compose
version: '3.8'
services:
  app:
    build: .
    ports:
      - "8080:8080"
    environment:
      - SPRING_PROFILES_ACTIVE=prod
      - SPRING_DATASOURCE_URL=jdbc:mysql://mysql:3306/app
    depends_on:
      - mysql
      - redis
    deploy:
      resources:
        limits:
          cpus: '1'
          memory: 512M
        reservations:
          cpus: '0.5'
          memory: 256M

  mysql:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: password
      MYSQL_DATABASE: app
    volumes:
      - mysql-data:/var/lib/mysql

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

volumes:
  mysql-data:
```
""",
        "code_example": """
```dockerfile
# 多阶段构建 - 阶段1: 构建
FROM maven:3.9-eclipse-temurin-17 AS builder

WORKDIR /app

# 复制依赖文件并下载依赖（利用Docker缓存）
COPY pom.xml .
COPY .mvn .mvn
COPY mvnw .
RUN ./mvnw dependency:go-offline

# 复制源码并构建
COPY src ./src
RUN ./mvnw clean package -DskipTests

# 多阶段构建 - 阶段2: 运行
FROM eclipse-temurin:17-jre-alpine

WORKDIR /app

# 安装必要的工具
RUN apk add --no-cache tzdata curl

# 复制构建产物
COPY --from=builder /app/target/*.jar app.jar

# 创建非root用户
RUN addgroup -S spring && adduser -S spring -G spring
USER spring:spring

# 健康检查
HEALTHCHECK --interval=30s --timeout=3s --start-period=40s --retries=3 \\
    CMD curl -f http://localhost:8080/actuator/health || exit 1

EXPOSE 8080
ENTRYPOINT ["java", \\
    "-XX:+UseContainerSupport", \\
    "-XX:MaxRAMPercentage=75.0", \\
    "-Djava.security.egd=file:/dev/./urandom", \\
    "-jar", "app.jar"]
```

### Kubernetes 部署配置

```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: spring-boot-app
  labels:
    app: spring-boot
spec:
  replicas: 3
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
  selector:
    matchLabels:
      app: spring-boot
  template:
    metadata:
      labels:
        app: spring-boot
        version: v1
    spec:
      containers:
      - name: app
        image: myapp:1.0.0
        ports:
        - containerPort: 8080
        env:
        - name: SPRING_PROFILES_ACTIVE
          value: "prod"
        - name: SPRING_DATASOURCE_URL
          valueFrom:
            configMapKeyRef:
              name: app-config
              key: datasource.url
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /actuator/health/liveness
            port: 8080
          initialDelaySeconds: 60
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /actuator/health/readiness
            port: 8080
          initialDelaySeconds: 30
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: spring-boot-service
spec:
  selector:
    app: spring-boot
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8080
  type: LoadBalancer
```

### Helm Chart 配置

```yaml
# values.yaml
replicaCount: 3

image:
  repository: myregistry/spring-boot-app
  pullPolicy: IfNotPresent
  tag: "1.0.0"

service:
  type: LoadBalancer
  port: 80

resources:
  limits:
    cpu: 500m
    memory: 512Mi
  requests:
    cpu: 250m
    memory: 256Mi

autoscaling:
  enabled: true
  minReplicas: 2
  maxReplicas: 10
  targetCPUUtilizationPercentage: 70
  targetMemoryUtilizationPercentage: 80
```
""",
        "advanced": """
### 高级容器优化

#### 1. 镜像体积优化

```dockerfile
# 使用 .dockerignore 排除不必要的文件
cat > .dockerignore << 'EOF'
**/.git
**/target
**/.mvn
**/.idea
**/*.iml
**/node_modules
**/test
EOF

# 使用 slim 版本基础镜像
FROM eclipse-temurin:17-jre-slim

# 清理不需要的文件
RUN apt-get update && \\
    apt-get install -y --no-install-recommends curl && \\
    rm -rf /var/lib/apt/lists/*

# 使用 jlink 创建最小化运行时（可选）
RUN jlink \\
    --add-modules java.base,java.sql,java.naming,jdk.unsupported \\
    --output /jre \\
    --no-man-pages \\
    --no-header-files
```

#### 2. 滚动更新配置

```yaml
# 支持零停机滚动更新
spec:
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1          # 最多额外创建1个Pod
      maxUnavailable: 0    # 不允许不可用的Pod

  minReadySeconds: 10    # 新Pod至少运行10秒才算Ready
```

#### 3. 自动扩缩容

```yaml
# HPA（Horizontal Pod Autoscaler）
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: spring-boot-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: spring-boot-app
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```
"""
    },

    "Cloud": {
        "title": "Spring Boot 云原生架构设计与部署",
        "intro": "本文将介绍如何构建云原生的Spring Boot应用，包括配置中心、服务发现、熔断降级、链路追踪等微服务核心组件。",
        "tech_stack": ["Spring Cloud", "Nacos", "Sentinel", "SkyWalking", "Spring Boot"],
        "key_points": [
            "服务注册与发现",
            "配置中心集中管理",
            "熔断降级与限流",
            "分布式链路追踪"
        ],
        "dependency": """
```xml
<dependencies>
    <!-- Spring Cloud Alibaba -->
    <dependency>
        <groupId>com.alibaba.cloud</groupId>
        <artifactId>spring-cloud-starter-alibaba-nacos-discovery</artifactId>
    </dependency>
    <dependency>
        <groupId>com.alibaba.cloud</groupId>
        <artifactId>spring-cloud-starter-alibaba-nacos-config</artifactId>
    </dependency>

    <!-- 熔断降级 -->
    <dependency>
        <groupId>com.alibaba.cloud</groupId>
        <artifactId>spring-cloud-starter-alibaba-sentinel</artifactId>
    </dependency>

    <!-- 链路追踪 -->
    <dependency>
        <groupId>org.apache.skywalking</groupId>
        <artifactId>apm-toolkit-trace</artifactId>
        <version>8.16.0</version>
    </dependency>
</dependencies>
```
""",
        "config": """
```yaml
# bootstrap.yml
spring:
  application:
    name: user-service
  cloud:
    nacos:
      discovery:
        server-addr: ${NACOS_HOST:localhost}:${NACOS_PORT:8848}
        namespace: ${NACOS_NAMESPACE:dev}
        group: DEFAULT_GROUP
      config:
        server-addr: ${NACOS_HOST:localhost}:${NACOS_PORT:8848}
        file-extension: yaml
        namespace: ${NACOS_NAMESPACE:dev}
        group: DEFAULT_GROUP

# application.yml
server:
  port: ${SERVER_PORT:8080}

management:
  endpoints:
    web:
      exposure:
        include: "*"
  metrics:
    export:
      prometheus:
        enabled: true

# Sentinel 配置
spring:
  cloud:
    sentinel:
      transport:
        dashboard: ${SENTINEL_DASHBOARD:localhost:8080}
        port: 8719
      eager: true
```
""",
        "code_example": """
```java
@Service
public class UserService {

    @Autowired
    private UserClient userClient;  // Feign 客户端

    @Autowired
    private RedisTemplate<String, Object> redisTemplate;

    /**
     * 融合了服务发现、熔断降级、缓存的示例
     */
    @SentinelResource(value = "getUserInfo",
            fallback = "getUserInfoFallback",
            blockHandler = "getUserInfoBlockHandler")
    @Cacheable(value = "user", key = "#userId", unless = "#result == null")
    public UserInfo getUserInfo(Long userId) {
        // 远程调用获取用户信息
        return userClient.getUserById(userId);
    }

    /**
     * 服务降级处理
     */
    public UserInfo getUserInfoFallback(Long userId, Throwable e) {
        log.error("获取用户信息失败，使用降级策略", e);
        // 返回缓存中的旧数据，或者返回默认值
        return UserInfo.builder()
                .id(userId)
                .name("未知用户")
                .status("DEGRADED")
                .build();
    }

    /**
     * 流量控制处理
     */
    public UserInfo getUserInfoBlockHandler(Long userId, BlockException e) {
        log.warn("获取用户信息被限流", e);
        throw new BusinessException("系统繁忙，请稍后重试");
    }

    /**
     * 使用 @TraceId 埋点
     */
    @Trace
    public void processUserAction(UserAction action) {
        // 业务逻辑处理
        log.info("处理用户操作: {}", action);
    }
}

/**
 * Feign 客户端 - 服务间调用
 */
@FeignClient(name = "order-service", fallback = OrderClientFallback.class)
public interface OrderClient {

    @GetMapping("/api/orders/user/{userId}")
    List<Order> getUserOrders(@PathVariable("userId") Long userId);
}

@Component
public class OrderClientFallback implements OrderClient {

    @Override
    public List<Order> getUserOrders(Long userId) {
        log.warn("订单服务调用失败，返回空列表");
        return Collections.emptyList();
    }
}

/**
 * 配置动态刷新
 */
@RefreshScope
@Configuration
public class AppConfig {

    @Value("${app.feature.enabled:true}")
    private boolean featureEnabled;

    public boolean isFeatureEnabled() {
        return featureEnabled;
    }
}
```
""",
        "advanced": """
### 高级云原生特性

#### 1. 灰度发布（金丝雀部署）

```yaml
# 使用 Nacos 的路由规则实现灰度
spring:
  cloud:
    nacos:
      discovery:
        metadata:
          version: 1.0.0  # 或 2.0.0（新版本）
          gray: false    # 或 true（灰度版本）
```

```java
// 灰度路由过滤器
@Component
public class GrayReleaseFilter implements Filter {

    @Value("${spring.application.name}")
    private String appName;

    @Override
    public void doFilter(ServletRequest request, ServletResponse response,
                        FilterChain chain) throws IOException, ServletException {

        // 检查用户是否在灰度名单中
        HttpServletRequest httpRequest = (HttpServletRequest) request;
        String userId = httpRequest.getHeader("X-User-Id");

        if (isUserInGrayList(userId)) {
            // 将流量路由到灰度版本
            RibbonFilterContextHolder.getCurrentContext()
                .add("version", "2.0.0");
        }

        chain.doFilter(request, response);
    }
}
```

#### 2. 分布式事务

```java
@Service
public class OrderService {

    @Autowired
    private InventoryClient inventoryClient;

    @Autowired
    private PaymentClient paymentClient;

    @GlobalTransactional(name = "create-order", rollbackFor = Exception.class)
    public void createOrder(Order order) {
        // 扣减库存
        inventoryClient.decreaseStock(order.getProductId(), order.getQuantity());

        // 创建订单
        orderRepository.save(order);

        // 发起支付
        paymentClient.pay(order);

        // 任何步骤失败，所有操作都会回滚
    }
}
```

#### 3. 优雅停机

```yaml
# application.yml
server:
  shutdown: graceful  # 启用优雅停机
  tomcat:
    connection-timeout: 30s

spring:
  lifecycle:
    timeout-per-shutdown-phase: 30s  # 优雅停机超时时间

management:
  endpoint:
    health:
      probes:
        enabled: true
```

```java
@PreDestroy
public void shutdown() {
    log.info("应用正在关闭，执行清理工作...");
    // 完成正在处理的任务
    // 关闭数据库连接池
    // 清理缓存
    log.info("清理工作完成");
}
```
"""
    },

    "Performance": {
        "title": "Spring Boot 高性能架构设计实战",
        "intro": "本文将深入探讨Spring Boot应用性能优化的核心策略，从JVM调优、数据库优化、缓存策略到异步处理，提供完整的性能优化方案。",
        "tech_stack": ["Spring Boot", "Redis", "HikariCP", "CompletableFuture", "Reactor"],
        "key_points": [
            "JVM 内存和 GC 调优",
            "数据库连接池优化",
            "多级缓存架构设计",
            "异步与响应式编程"
        ],
        "dependency": """
```xml
<dependencies>
    <!-- Redis -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-data-redis</artifactId>
    </dependency>

    <!-- Caffeine 本地缓存 -->
    <dependency>
        <groupId>com.github.ben-manes.caffeine</groupId>
        <artifactId>caffeine</artifactId>
    </dependency>

    <!-- 响应式编程（可选） -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-webflux</artifactId>
    </dependency>
</dependencies>
```
""",
        "config": """
```yaml
spring:
  datasource:
    hikari:
      # 连接池大小 = (CPU核心数 * 2) + 磁盘数
      maximum-pool-size: 20
      minimum-idle: 5
      connection-timeout: 30000
      idle-timeout: 600000
      max-lifetime: 1800000

  data:
    redis:
      host: localhost
      port: 6379
      lettuce:
        pool:
          max-active: 20
          max-idle: 10
          min-idle: 5

  cache:
    type: caffeine
    caffeine:
      spec: maximumSize=1000,expireAfterWrite=10m
```
""",
        "code_example": """
```java
@Service
public class ProductService {

    @Autowired
    private ProductRepository productRepository;

    @Autowired
    private RedisTemplate<String, Object> redisTemplate;

    @Autowired
    private CacheManager cacheManager;

    /**
     * 三级缓存：本地缓存 -> Redis -> 数据库
     */
    @Cacheable(value = "product-local", key = "#id", unless = "#result == null")
    public Product getProduct(Long id) {
        // 1. 本地缓存（Caffeine）自动处理

        // 2. 检查 Redis
        String redisKey = "product:" + id;
        Product product = (Product) redisTemplate.opsForValue().get(redisKey);
        if (product != null) {
            return product;
        }

        // 3. 查询数据库
        product = productRepository.findById(id).orElse(null);
        if (product != null) {
            // 写入 Redis，设置随机过期时间防止缓存雪崩
            int randomMinutes = 30 + ThreadLocalRandom.current().nextInt(10);
            redisTemplate.opsForValue().set(redisKey, product,
                Duration.ofMinutes(randomMinutes));
        }

        return product;
    }

    /**
     * 批量异步处理
     */
    @Async("taskExecutor")
    public CompletableFuture<Void> processProductBatch(List<Product> products) {
        List<CompletableFuture<Void>> futures = products.stream()
            .map(product -> CompletableFuture.runAsync(() -> {
                // 异步处理每个产品
                processSingleProduct(product);
            }, taskExecutor))
            .collect(Collectors.toList());

        return CompletableFuture.allOf(futures.toArray(new CompletableFuture[0]));
    }

    /**
     * 响应式查询（WebFlux）
     */
    public Flux<Product> getProductReactive() {
        return productRepository.findAll()
            .flatMap(product -> Mono.just(product)
                .timeout(Duration.ofMillis(500))
                .onErrorResume(e -> Mono.empty()));
    }
}

/**
 * 异步任务执行器配置
 */
@Configuration
@EnableAsync
public class AsyncConfig {

    @Bean("taskExecutor")
    public Executor taskExecutor() {
        ThreadPoolTaskExecutor executor = new ThreadPoolTaskExecutor();
        executor.setCorePoolSize(10);
        executor.setMaxPoolSize(50);
        executor.setQueueCapacity(200);
        executor.setThreadNamePrefix("async-task-");
        executor.setRejectedExecutionHandler(new ThreadPoolExecutor.CallerRunsPolicy());
        executor.setWaitForTasksToCompleteOnShutdown(true);
        executor.setAwaitTerminationSeconds(60);
        executor.initialize();
        return executor;
    }
}

/**
 * 数据库查询优化
 */
@Repository
public interface ProductRepository extends JpaRepository<Product, Long> {

    // 使用 JOIN FETCH 避免 N+1 查询
    @Query("SELECT p FROM Product p LEFT JOIN FETCH p.category WHERE p.id = :id")
    Optional<Product> findByIdWithCategory(@Param("id") Long id);

    // 使用 @EntityGraph
    @EntityGraph(attributePaths = {"category", "tags"})
    List<Product> findActiveProducts(Pageable pageable);

    // 批量插入
    @Modifying
    @Query(value = "INSERT INTO products (name, price) VALUES (:name, :price)", nativeQuery = true)
    void batchInsert(@Param("name") String name, @Param("price") BigDecimal price);
}
```
""",
        "advanced": """
### 高级性能优化

#### 1. JVM 调优参数

```bash
# 生产环境推荐配置
java -jar app.jar \\
    -Xms4g \\
    -Xmx4g \\
    -XX:+UseG1GC \\
    -XX:MaxGCPauseMillis=200 \\
    -XX:G1HeapRegionSize=16m \\
    -XX:InitiatingHeapOccupancyPercent=35 \\
    -XX:+ExplicitGCInvokesConcurrent \\
    -XX:+UseStringDeduplication \\
    -XX:+PrintGCDetails \\
    -XX:+PrintGCDateStamps \\
    -Xloggc:gc.log \\
    -XX:+UseGCLogFileRotation \\
    -XX:NumberOfGCLogFiles=10 \\
    -XX:GCLogFileSize=10M
```

#### 2. 预热与缓存刷写

```java
@Service
public class CacheWarmupService {

    @Autowired
    private ProductRepository productRepository;

    @Autowired
    private CacheManager cacheManager;

    /**
     * 应用启动后预热缓存
     */
    @EventListener(ApplicationReadyEvent.class)
    public void warmupCache() {
        log.info("开始预热缓存...");

        // 预热热门商品
        List<Product> hotProducts = productRepository.findHotProducts();

        for (Product product : hotProducts) {
            Cache cache = cacheManager.getCache("product-local");
            if (cache != null) {
                cache.put(product.getId(), product);
            }
        }

        log.info("缓存预热完成，共预热 {} 个商品", hotProducts.size());
    }
}
```

#### 3. 读写分离

```java
@Configuration
public class DataSourceConfig {

    @Bean
    @Primary
    public DataSource masterDataSource() {
        HikariConfig config = new HikariConfig();
        config.setUrl("jdbc:mysql://master-host:3306/db");
        return new HikariDataSource(config);
    }

    @Bean
    public DataSource slaveDataSource() {
        HikariConfig config = new HikariConfig();
        config.setUrl("jdbc:mysql://slave-host:3306/db");
        return new HikariDataSource(config);
    }

    @Bean
    public DataSource routingDataSource() {
        Map<Object, Object> targetDataSources = new HashMap<>();
        targetDataSources.put("master", masterDataSource());
        targetDataSources.put("slave", slaveDataSource());

        RoutingDataSource routingDataSource = new RoutingDataSource();
        routingDataSource.setTargetDataSources(targetDataSources);
        routingDataSource.setDefaultTargetDataSource(masterDataSource());
        return routingDataSource;
    }
}

// 使用注解指定数据源
@Service
public class ProductService {

    @Master  // 写操作使用主库
    public void saveProduct(Product product) {
        productRepository.save(product);
    }

    @Slave  // 读操作使用从库
    public Product getProduct(Long id) {
        return productRepository.findById(id).orElse(null);
    }
}
```
"""
    },

    "Security": {
        "title": "Spring Security 企业级安全认证实战",
        "intro": "本文将详细介绍如何使用Spring Security构建企业级安全认证系统，包括JWT认证、OAuth2授权、RBAC权限管理、接口安全防护等。",
        "tech_stack": ["Spring Security", "JWT", "OAuth2", "Spring Boot", "Redis"],
        "key_points": [
            "JWT 无状态认证",
            "OAuth2 + JWT 授权流程",
            "RBAC 角色权限管理",
            "API 接口安全防护"
        ],
        "dependency": """
```xml
<dependencies>
    <!-- Spring Security -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-security</artifactId>
    </dependency>

    <!-- JWT 支持 -->
    <dependency>
        <groupId>io.jsonwebtoken</groupId>
        <artifactId>jjwt-api</artifactId>
        <version>0.11.5</version>
    </dependency>
    <dependency>
        <groupId>io.jsonwebtoken</groupId>
        <artifactId>jjwt-impl</artifactId>
        <version>0.11.5</version>
    </dependency>
    <dependency>
        <groupId>io.jsonwebtoken</groupId>
        <artifactId>jjwt-jackson</artifactId>
        <version>0.11.5</version>
    </dependency>

    <!-- OAuth2 -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-oauth2-resource-server</artifactId>
    </dependency>
</dependencies>
```
""",
        "config": """
```yaml
# application.yml
spring:
  security:
    jwt:
      secret: ${JWT_SECRET:your-256-bit-secret-key-for-jwt-token-generation}
      expiration: ${JWT_EXPIRATION:86400000}  # 24小时

    oauth2:
      resourceserver:
        jwt:
          issuer-uri: https://auth-server.com

  redis:
    host: localhost
    port: 6379
```
""",
        "code_example": """
```java
@Configuration
@EnableWebSecurity
@EnableGlobalMethodSecurity(prePostEnabled = true)
public class SecurityConfig {

    @Autowired
    private JwtAuthenticationFilter jwtAuthenticationFilter;

    @Bean
    public SecurityFilterChain filterChain(HttpSecurity http) throws Exception {
        http
            .csrf().disable()
            .sessionManagement()
                .sessionCreationPolicy(SessionCreationPolicy.STATELESS)
            .and()
            .authorizeRequests()
                .antMatchers("/api/auth/**").permitAll()
                .antMatchers("/api/public/**").permitAll()
                .antMatchers("/api/admin/**").hasRole("ADMIN")
                .anyRequest().authenticated()
            .and()
            .addFilterBefore(jwtAuthenticationFilter,
                UsernamePasswordAuthenticationFilter.class);

        return http.build();
    }

    @Bean
    public PasswordEncoder passwordEncoder() {
        return new BCryptPasswordEncoder();
    }
}

/**
 * JWT 认证过滤器
 */
@Component
public class JwtAuthenticationFilter extends OncePerRequestFilter {

    @Autowired
    private JwtTokenProvider tokenProvider;

    @Autowired
    private UserDetailsService userDetailsService;

    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                   HttpServletResponse response,
                                   FilterChain chain) throws ServletException, IOException {

        String token = resolveToken(request);

        if (token != null && tokenProvider.validateToken(token)) {
            String username = tokenProvider.getUsernameFromToken(token);
            UserDetails userDetails = userDetailsService.loadUserByUsername(username);
            UsernamePasswordAuthenticationToken authentication =
                new UsernamePasswordAuthenticationToken(
                    userDetails, null, userDetails.getAuthorities());
            authentication.setDetails(new WebAuthenticationDetailsSource()
                .buildDetails(request));
            SecurityContextHolder.getContext().setAuthentication(authentication);
        }

        chain.doFilter(request, response);
    }

    private String resolveToken(HttpServletRequest request) {
        String bearerToken = request.getHeader("Authorization");
        if (bearerToken != null && bearerToken.startsWith("Bearer ")) {
            return bearerToken.substring(7);
        }
        return null;
    }
}

/**
 * JWT Token 生成与验证
 */
@Component
public class JwtTokenProvider {

    @Value("${spring.security.jwt.secret}")
    private String secret;

    @Value("${spring.security.jwt.expiration}")
    private long expiration;

    public String generateToken(Authentication authentication) {
        UserPrincipal userPrincipal = (UserPrincipal) authentication.getPrincipal();

        Date now = new Date();
        Date expiryDate = new Date(now.getTime() + expiration);

        return Jwts.builder()
            .setSubject(userPrincipal.getUsername())
            .setIssuedAt(now)
            .setExpiration(expiryDate)
            .claim("userId", userPrincipal.getId())
            .claim("roles", userPrincipal.getAuthorities())
            .signWith(SignatureAlgorithm.HS256, secret)
            .compact();
    }

    public boolean validateToken(String token) {
        try {
            Jwts.parser().setSigningKey(secret).parseClaimsJws(token);
            return true;
        } catch (JwtException e) {
            log.error("JWT token is invalid: {}", e.getMessage());
        }
        return false;
    }
}

/**
 * RBAC 权限注解使用
 */
@RestController
@RequestMapping("/api")
public class UserController {

    @PreAuthorize("hasRole('ADMIN')")
    @GetMapping("/users")
    public List<User> getAllUsers() {
        return userService.findAll();
    }

    @PreAuthorize("hasAnyRole('ADMIN', 'USER')")
    @GetMapping("/users/{id}")
    public User getUser(@PathVariable Long id) {
        return userService.findById(id);
    }

    @PreAuthorize("hasAuthority('USER_WRITE')")
    @PostMapping("/users")
    public User createUser(@RequestBody User user) {
        return userService.save(user);
    }

    @PreAuthorize("@securityService.isOwner(#id, authentication.name)")
    @DeleteMapping("/users/{id}")
    public void deleteUser(@PathVariable Long id) {
        userService.deleteById(id);
    }
}
```
""",
        "advanced": """
### 高级安全特性

#### 1. 双token机制（Access Token + Refresh Token）

```java
@Service
public class AuthService {

    @Autowired
    private JwtTokenProvider tokenProvider;

    @Autowired
    private RedisTemplate<String, Object> redisTemplate;

    public TokenPair generateTokenPair(User user) {
        // Access Token（短期，如2小时）
        String accessToken = tokenProvider.generateAccessToken(user);

        // Refresh Token（长期，如7天）
        String refreshToken = tokenProvider.generateRefreshToken(user);

        // 将 Refresh Token 存入 Redis
        String redisKey = "refresh_token:" + user.getId();
        redisTemplate.opsForValue().set(redisKey, refreshToken,
            Duration.ofDays(7));

        return new TokenPair(accessToken, refreshToken);
    }

    public String refreshAccessToken(String refreshToken) {
        // 验证 Refresh Token
        if (!tokenProvider.validateRefreshToken(refreshToken)) {
            throw new InvalidTokenException("Invalid refresh token");
        }

        // 从 Refresh Token 获取用户信息
        Long userId = tokenProvider.getUserIdFromRefreshToken(refreshToken);
        User user = userService.findById(userId);

        // 生成新的 Access Token
        return tokenProvider.generateAccessToken(user);
    }
}
```

#### 2. OAuth2 + JWT 授权码模式

```java
@Configuration
@EnableAuthorizationServer
public class AuthorizationServerConfig extends AuthorizationServerConfigurerAdapter {

    @Autowired
    private AuthenticationManager authenticationManager;

    @Override
    public void configure(ClientDetailsServiceConfigurer clients) throws Exception {
        clients.inMemory()
            .withClient("client-app")
            .secret("{bcrypt}$2a$10$...")
            .authorizedGrantTypes("authorization_code", "refresh_token")
            .scopes("read", "write")
            .redirectUris("http://localhost:8081/callback")
            .accessTokenValiditySeconds(7200)
            .refreshTokenValiditySeconds(604800);
    }
}
```

#### 3. API 安全防护

```java
@Component
public class RateLimitingFilter extends OncePerRequestFilter {

    @Autowired
    private RedisTemplate<String, String> redisTemplate;

    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                   HttpServletResponse response,
                                   FilterChain chain) throws ServletException, IOException {
        String key = "rate_limit:" + getClientIp(request);

        String count = redisTemplate.opsForValue().get(key);

        if (count == null) {
            redisTemplate.opsForValue().set(key, "1", Duration.ofMinutes(1));
        } else {
            int currentCount = Integer.parseInt(count);
            if (currentCount >= 100) {
                response.setStatus(429);
                response.getWriter().write("Too many requests");
                return;
            }
            redisTemplate.opsForValue().increment(key);
        }

        chain.doFilter(request, response);
    }
}
```
"""
    }
}

def get_template(category):
    """获取指定类别的技术模板"""
    return TOPIC_TEMPLATES.get(category)
