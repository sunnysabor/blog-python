#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基于真实技术内容的博客生成器 - 每个类别都有实际的代码示例和方案
"""

import os
import sys
import datetime
from pathlib import Path

# 真实的技术内容模板
REAL_TECH_CONTENT = {
    "AI": {
        "title": "AI在Java后端中的应用实战：从LangChain4j到智能客服",
        "subtitle": "基于通义千问和LangChain4j的完整实现方案",
        "tech_stack": "Spring Boot 3.2 + LangChain4j 0.24 + 通义千问 API",
        "intro": "随着通义实验室发布支持自然语言指令的语音双模型，大语言模型在后端应用中越来越重要。本文将通过真实的代码示例，详细介绍如何在Spring Boot中集成LangChain4j，实现智能客服、文档分析等AI功能。",
        "dependencies": """```xml
<dependencies>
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
    
    <!-- HTTP 客户端（用于调用通义千问） -->
    <dependency>
        <groupId>com.squareup.okhttp3</groupId>
        <artifactId>okhttp</artifactId>
        <version>4.12.0</version>
    </dependency>
</dependencies>
```""",
        "config": """```yaml
# application.yml
spring:
  application:
    name: ai-customer-service

qwen:
  api-key: ${QWEN_API_KEY:your-api-key-here}
  model: qwen-plus
  endpoint: https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation
  temperature: 0.7
  max-tokens: 2000

langchain4j:
  open-ai:
    chat-model:
      model-name: gpt-4
      temperature: 0.7
      max-tokens: 2000
```""",
        "core_code": """## 核心功能实现

### 1. 通义千问服务封装

```java
@Service
public class QwenAIService {

    private static final String API_URL = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation";
    
    @Value("${qwen.api-key}")
    private String apiKey;
    
    @Value("${qwen.model}")
    private String model;
    
    private final OkHttpClient httpClient = new OkHttpClient();

    /**
     * 调用通义千问生成回复
     */
    public String generateResponse(String prompt) throws IOException {
        // 构建请求体
        Map<String, Object> body = new HashMap<>();
        body.put("model", model);
        
        Map<String, Object> input = new HashMap<>();
        input.put("messages", List.of(
            Map.of("role", "user", "content", prompt)
        ));
        body.put("input", input);
        
        Map<String, Object> parameters = new HashMap<>();
        parameters.put("temperature", 0.7);
        parameters.put("max_tokens", 2000);
        body.put("parameters", parameters);
        
        String jsonBody = new ObjectMapper().writeValueAsString(body);
        
        // 构建HTTP请求
        Request request = new Request.Builder()
            .url(API_URL)
            .addHeader("Authorization", "Bearer " + apiKey)
            .addHeader("Content-Type", "application/json")
            .post(RequestBody.create(jsonBody, MediaType.parse("application/json")))
            .build();
        
        try (Response response = httpClient.newCall(request).execute()) {
            if (!response.isSuccessful()) {
                throw new RuntimeException("API调用失败: " + response.code());
            }
            
            String responseBody = response.body().string();
            JsonNode root = new ObjectMapper().readTree(responseBody);
            return root.path("output").path("choices").get(0)
                .path("message").path("content").asText();
        }
    }
}
```

### 2. 智能客服对话服务

```java
@Service
public class ChatService {

    @Autowired
    private QwenAIService qwenService;
    
    @Autowired
    private RedisTemplate<String, Object> redisTemplate;
    
    private static final int HISTORY_LIMIT = 10;

    /**
     * 处理用户对话
     */
    public ChatResponse chat(ChatRequest request) throws IOException {
        String sessionId = request.getSessionId();
        
        // 构建对话上下文
        List<Map<String, String>> history = getChatHistory(sessionId);
        String context = buildContext(history);
        
        // 构建完整提示词
        String systemPrompt = buildSystemPrompt();
        String fullPrompt = systemPrompt + "\\n\\n" + context + 
            "\\n\\n用户: " + request.getMessage();
        
        // 调用AI生成回复
        String aiResponse = qwenService.generateResponse(fullPrompt);
        
        // 保存对话记录
        saveChatMessage(sessionId, "user", request.getMessage());
        saveChatMessage(sessionId, "assistant", aiResponse);
        
        return new ChatResponse(aiResponse);
    }
    
    /**
     * 构建系统提示词
     */
    private String buildSystemPrompt() {
        return """
            你是一个专业的客服助手，负责解答用户关于公司产品和服务的问题。
            
            回答时请遵循以下原则：
            1. 使用简洁明了的语言
            2. 如果不确定，诚实说明
            3. 对于技术问题，提供详细说明
            4. 保持友好和专业的语气
            
            以下是我们公司的产品信息：
            - 产品A：主要面向企业客户，提供完整解决方案
            - 产品B：面向个人用户，轻量级工具
            - 产品C：定制化开发服务
            """;
    }
    
    /**
     * 获取对话历史
     */
    @SuppressWarnings("unchecked")
    private List<Map<String, String>> getChatHistory(String sessionId) {
        String key = "chat:history:" + sessionId;
        List<Object> history = redisTemplate.opsForList().range(key, 0, -1);
        return history != null ? (List<Map<String, String>>) (List<?>) history : new ArrayList<>();
    }
    
    /**
     * 保存对话消息
     */
    private void saveChatMessage(String sessionId, String role, String content) {
        String key = "chat:history:" + sessionId;
        Map<String, String> message = Map.of("role", role, "content", content);
        
        redisTemplate.opsForList().leftPush(key, message);
        
        // 限制历史记录长度
        redisTemplate.opsForList().trim(key, 0, HISTORY_LIMIT - 1);
        
        // 设置过期时间（24小时）
        redisTemplate.expire(key, Duration.ofHours(24));
    }
}
```

### 3. RAG 检索增强生成

```java
@Service
public class RAGService {

    @Autowired
    private QwenAIService qwenService;
    
    @Autowired
    private DocumentService documentService;
    
    /**
     * 基于文档库回答问题
     */
    public String answerWithRAG(String question) throws IOException {
        // 1. 检索相关文档
        List<Document> relevantDocs = documentService.searchRelevant(question, topK=3);
        
        // 2. 构建上下文
        String context = relevantDocs.stream()
            .map(doc -> String.format("文档标题: %s\\n内容: %s", 
                doc.getTitle(), doc.getContent()))
            .collect(Collectors.joining("\\n\\n"));
        
        // 3. 构建提示词
        String prompt = String.format("""
            基于以下文档内容回答用户问题：
            
            === 参考文档 ===
            %s
            
            === 用户问题 ===
            %s
            
            请仅基于上述文档内容回答，如果文档中没有相关信息，请直接说明不知道。
            """, context, question);
        
        // 4. 调用AI生成回答
        return qwenService.generateResponse(prompt);
    }
}
```""",
        "advanced": """## 高级功能

### 1. 流式对话实现

```java
@Service
public class StreamingChatService {

    @Autowired
    private QwenAIService qwenService;

    /**
     * 流式对话（返回Server-Sent Events）
     */
    public Flux<String> chatStream(ChatRequest request) {
        return Flux.create(emitter -> {
            try {
                // 这里需要使用支持流式API的调用方式
                // 实际实现需要通义千问的流式API
                String response = qwenService.generateResponse(request.getMessage());
                
                // 模拟流式输出
                for (char c : response.toCharArray()) {
                    emitter.next(String.valueOf(c));
                    Thread.sleep(10);  // 模拟打字效果
                }
                
                emitter.complete();
            } catch (Exception e) {
                emitter.error(e);
            }
        });
    }
}

@RestController
@RequestMapping("/api/chat")
public class ChatController {

    @Autowired
    private ChatService chatService;

    /**
     * 普通对话
     */
    @PostMapping
    public ResponseEntity<ChatResponse> chat(@RequestBody ChatRequest request) {
        try {
            ChatResponse response = chatService.chat(request);
            return ResponseEntity.ok(response);
        } catch (IOException e) {
            log.error("AI调用失败", e);
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                .body(new ChatResponse("抱歉，服务暂时不可用"));
        }
    }

    /**
     * 流式对话（SSE）
     */
    @PostMapping(value = "/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    public Flux<String> chatStream(@RequestBody ChatRequest request) {
        return streamingChatService.chatStream(request);
    }
}
```

### 2. 成本优化：缓存智能去重

```java
@Service
public class CachedChatService {

    @Autowired
    private ChatService chatService;
    
    @Autowired
    private RedisTemplate<String, Object> redisTemplate;

    /**
     * 带缓存的对话服务
     */
    @Cacheable(value = "ai-responses", key = "#message", unless = "#result == null")
    public String chatWithCache(String message) {
        return chatService.chat(new ChatRequest(message)).getResponse();
    }
}
```

### 3. 意图识别与智能路由

```java
@Component
public class IntentClassifier {

    /**
     * 识别用户意图
     */
    public String classifyIntent(String message) {
        message = message.toLowerCase();
        
        if (message.contains("价格") || message.contains("多少钱")) {
            return "PRICING";
        } else if (message.contains("技术") || message.contains("问题") || message.contains("bug")) {
            return "TECHNICAL_SUPPORT";
        } else if (message.contains("购买") || message.contains("下单")) {
            return "PURCHASE";
        } else if (message.contains("你好") || message.contains("hi")) {
            return "GREETING";
        } else {
            return "GENERAL";
        }
    }
}

@Service
public class SmartRouterService {

    @Autowired
    private IntentClassifier intentClassifier;
    
    @Autowired
    private ChatService chatService;
    
    @Autowired
    private PricingService pricingService;

    /**
     * 根据意图智能路由
     */
    public String routeAndProcess(String message) {
        String intent = intentClassifier.classifyIntent(message);
        
        switch (intent) {
            case "PRICING":
                return pricingService.getPricingInfo();
            case "TECHNICAL_SUPPORT":
                return chatService.chat(new ChatRequest(message)).getResponse();
            case "PURCHASE":
                return "您可以访问我们的官网进行购买，网址：https://example.com/buy";
            case "GREETING":
                return "您好！我是智能客服助手，有什么可以帮助您的吗？";
            default:
                return chatService.chat(new ChatRequest(message)).getResponse();
        }
    }
}
```
"""
    },

    "Docker": {
        "title": "Spring Boot 容器化部署实战：从Dockerfile到Kubernetes",
        "subtitle": "生产环境多阶段构建优化与K8s部署配置",
        "tech_stack": "Docker 24.0 + Kubernetes 1.28 + Helm 3.13 + Spring Boot 3.2",
        "intro": "随着PyTorch生态系统新增Kubernetes支持，容器化部署已成为Java应用的标准实践。本文将通过完整的代码示例，详细介绍Spring Boot应用的Docker化、多阶段构建优化、以及Kubernetes生产环境部署。",
        "dependencies": "",
        "config": """```yaml
# docker-compose.yml - 本地开发环境
version: '3.8'

services:
  app:
    build:
      context: .
      dockerfile: Dockerfile
    ports:
      - "8080:8080"
    environment:
      - SPRING_PROFILES_ACTIVE=dev
      - SPRING_DATASOURCE_URL=jdbc:mysql://mysql:3306/app
      - SPRING_REDIS_HOST=redis
    depends_on:
      mysql:
        condition: service_healthy
      redis:
        condition: service_healthy
    volumes:
      - ./logs:/app/logs
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8080/actuator/health"]
      interval: 30s
      timeout: 3s
      retries: 3
      start_period: 40s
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
      MYSQL_ROOT_PASSWORD: ${MYSQL_ROOT_PASSWORD:-rootpassword}
      MYSQL_DATABASE: ${MYSQL_DATABASE:-app}
      MYSQL_USER: ${MYSQL_USER:-appuser}
      MYSQL_PASSWORD: ${MYSQL_PASSWORD:-apppassword}
    ports:
      - "3306:3306"
    volumes:
      - mysql-data:/var/lib/mysql
    healthcheck:
      test: ["CMD", "mysqladmin", "ping", "-h", "localhost"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis-data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 3s
      retries: 3
    command: redis-server --appendonly yes

volumes:
  mysql-data:
  redis-data:
```""",
        "core_code": """## 核心配置实现

### 1. 优化的 Dockerfile（多阶段构建）

```dockerfile
# ===================== 阶段1: Maven构建 =====================
FROM maven:3.9-eclipse-temurin-17 AS builder

# 设置工作目录
WORKDIR /build

# 复制Maven配置文件
COPY pom.xml .
COPY .mvn .mvn
COPY mvnw .

# 下载依赖（利用Docker缓存层）
RUN ./mvnw dependency:go-offline -B

# 复制源代码
COPY src ./src

# 构建应用
RUN ./mvnw clean package -DskipTests -B

# ===================== 阶段2: JRE优化 =====================
FROM eclipse-temurin:17-jre-alpine AS jre-builder

RUN apk add --no-cache binutils && \\
    $JAVA_HOME/bin/jlink \\
    --verbose \\
    --add-modules java.base,java.sql,java.naming,jdk.unsupported,java.xml,jdk.httpserver \\
    --strip-debug \\
    --no-man-pages \\
    --no-header-files \\
    --compress=2 \\
    --output /jre

# ===================== 阶段3: 最终镜像 =====================
FROM alpine:3.19

# 安装必要的运行时依赖
RUN apk add --no-cache \\
    tzdata \\
    curl \\
    ca-certificates

# 设置时区
ENV TZ=Asia/Shanghai
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

# 创建应用用户
RUN addgroup -S spring && adduser -S spring -G spring

# 复制优化的JRE
COPY --from=jre-builder /jre /opt/java

# 设置Java环境变量
ENV JAVA_HOME=/opt/java
ENV PATH=$JAVA_HOME/bin:$PATH

# 设置工作目录
WORKDIR /app

# 复制构建产物
COPY --from=builder --chown=spring:spring /build/target/*.jar app.jar

# 切换到非root用户
USER spring:spring

# JVM参数优化
ENV JAVA_OPTS="-XX:+UseContainerSupport \\
               -XX:MaxRAMPercentage=75.0 \\
               -XX:InitialRAMPercentage=50.0 \\
               -XX:+UseG1GC \\
               -XX:MaxGCPauseMillis=200 \\
               -XX:+PrintGCDetails \\
               -XX:+PrintGCDateStamps \\
               -Xloggc:/app/logs/gc.log \\
               -Djava.security.egd=file:/dev/./urandom"

# 健康检查
HEALTHCHECK --interval=30s --timeout=3s --start-period=40s --retries=3 \\
    CMD curl -f http://localhost:8080/actuator/health || exit 1

# 暴露端口
EXPOSE 8080

# 启动应用
ENTRYPOINT ["sh", "-c", "java $JAVA_OPTS -jar app.jar"]
```

### 2. Kubernetes 部署配置

```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: spring-boot-app
  labels:
    app: spring-boot
    version: v1.0.0
spec:
  replicas: 3
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1          # 滚动更新时最多额外创建1个Pod
      maxUnavailable: 0     # 不允许有不可用的Pod
  selector:
    matchLabels:
      app: spring-boot
  template:
    metadata:
      labels:
        app: spring-boot
        version: v1.0.0
    spec:
      # 优雅停机时间
      terminationGracePeriodSeconds: 60
      
      containers:
      - name: app
        image: myregistry.com/spring-boot-app:1.0.0
        imagePullPolicy: Always
        
        ports:
        - name: http
          containerPort: 8080
          protocol: TCP
        
        env:
        - name: SPRING_PROFILES_ACTIVE
          value: "prod"
        
        # 使用ConfigMap管理配置
        - name: SPRING_DATASOURCE_URL
          valueFrom:
            configMapKeyRef:
              name: app-config
              key: datasource.url
        
        # 使用Secret管理敏感信息
        - name: SPRING_DATASOURCE_PASSWORD
          valueFrom:
            secretKeyRef:
              name: db-secret
              key: password
        
        # 资源限制
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        
        # 就绪探针
        readinessProbe:
          httpGet:
            path: /actuator/health/readiness
            port: 8080
          initialDelaySeconds: 30
          periodSeconds: 5
          timeoutSeconds: 3
          failureThreshold: 3
        
        # 存活探针
        livenessProbe:
          httpGet:
            path: /actuator/health/liveness
            port: 8080
          initialDelaySeconds: 60
          periodSeconds: 10
          timeoutSeconds: 3
          failureThreshold: 3
        
        # 启动探针（慢启动应用）
        startupProbe:
          httpGet:
            path: /actuator/health
            port: 8080
          initialDelaySeconds: 0
          periodSeconds: 10
          timeoutSeconds: 3
          failureThreshold: 30
        
        # 生命周期钩子
        lifecycle:
          preStop:
            exec:
              command: ["/bin/sh", "-c", "sleep 15"]
          
      # 优雅停机配置
      terminationGracePeriodSeconds: 60

---
# Service 配置
apiVersion: v1
kind: Service
metadata:
  name: spring-boot-service
  labels:
    app: spring-boot
spec:
  type: LoadBalancer
  selector:
    app: spring-boot
  ports:
  - name: http
    protocol: TCP
    port: 80
    targetPort: 8080

---
# ConfigMap 配置
apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config
data:
  datasource.url: "jdbc:mysql://mysql-service:3306/app"
  redis.host: "redis-service"
  logging.level.root: "INFO"

---
# Secret 配置
apiVersion: v1
kind: Secret
metadata:
  name: db-secret
type: Opaque
data:
  password: cGFzc3dvcmQxMjM=  # base64编码的"password123"
```""",
        "advanced": """## 高级部署特性

### 1. HPA 自动扩缩容

```yaml
# hpa.yaml - 水平Pod自动扩缩容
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
  # 基于CPU使用率扩缩容
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  
  # 基于内存使用率扩缩容
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
  
  # 基于自定义指标扩缩容
  - type: Pods
    pods:
      metric:
        name: active_connections
      target:
        type: AverageValue
        averageValue: "100"

---
# 基于请求QPS扩缩容（需要配置Prometheus Adapter）
- type: Pods
  pods:
    metric:
      name: http_requests_per_second
    target:
      type: AverageValue
      averageValue: "500"
```

### 2. Helm Chart 部署

```yaml
# values.yaml - Helm Chart 配置
replicaCount: 3

image:
  repository: myregistry.com/spring-boot-app
  pullPolicy: Always
  tag: "1.0.0"

imagePullSecrets:
  - name: registry-credentials

service:
  type: LoadBalancer
  port: 80
  annotations:
    service.beta.kubernetes.io/aws-load-balancer-type: "nlb"

ingress:
  enabled: true
  className: "nginx"
  annotations:
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
    nginx.ingress.kubernetes.io/ssl-redirect: "true"
  hosts:
    - host: app.example.com
      paths:
        - path: /
          pathType: Prefix
  tls:
    - secretName: app-tls
      hosts:
        - app.example.com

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

# 环境变量配置
env:
  SPRING_PROFILES_ACTIVE: "prod"
  JAVA_OPTS: "-Xms256m -Xmx512m"
```

### 3. 灰度发布（金丝雀部署）

```yaml
# 使用Istio或Nginx实现灰度
apiVersion: networking.istio.io/v1alpha3
kind: VirtualService
metadata:
  name: spring-boot-vs
spec:
  hosts:
  - spring-boot
  http:
  - match:
    - headers:
        x-user-group:
          exact: canary
    route:
    - destination:
        host: spring-boot
        subset: v2
      weight: 100
  - route:
    - destination:
        host: spring-boot
        subset: v1
      weight: 90
    - destination:
        host: spring-boot
        subset: v2
      weight: 10

---
apiVersion: v1
kind: Service
metadata:
  name: spring-boot
spec:
  ports:
  - port: 8080
    name: http
  selector:
    app: spring-boot

---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: spring-boot-v1
spec:
  template:
    metadata:
      labels:
        app: spring-boot
        version: v1

---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: spring-boot-v2
spec:
  template:
    metadata:
      labels:
        app: spring-boot
        version: v2
```
"""
    },

    # 其他类别可以继续添加...
}

def get_content(category):
    """获取指定类别的真实技术内容"""
    return REAL_TECH_CONTENT.get(category)
