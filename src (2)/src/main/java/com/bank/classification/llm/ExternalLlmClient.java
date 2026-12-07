package com.bank.classification.llm;

import com.bank.classification.config.LlmProperties;
import com.bank.classification.dto.LlmRequest;
import com.bank.classification.dto.LlmResponse;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.web.client.RestTemplateBuilder;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestTemplate;

import java.time.Duration;
import java.util.List;
import java.util.Map;

/**
 * Внешний провайдер LLM (например, OpenAI или совместимый шлюз).
 * Читает настройки (URL, ключ, таймауты) из защищенной конфигурации.
 */
@Component
public class ExternalLlmClient implements LlmClient {

    private static final Logger log = LoggerFactory.getLogger(ExternalLlmClient.class);
    private static final String PROVIDER_NAME = "openai";

    private final LlmProperties.ProviderConfig providerConfig;
    private final RestTemplate restTemplate;

    public ExternalLlmClient(LlmProperties properties, RestTemplateBuilder restTemplateBuilder) {
        this.providerConfig = properties.getProviders() != null ? properties.getProviders().get(PROVIDER_NAME) : null;
        Duration timeout = Duration.ofSeconds(5);
        if (providerConfig != null && providerConfig.getTimeout() != null) {
            timeout = Duration.parse("PT" + providerConfig.getTimeout());
        }
        this.restTemplate = restTemplateBuilder
                .setConnectTimeout(timeout)
                .setReadTimeout(timeout)
                .build();
    }

    @Override
    public LlmResponse generate(LlmRequest request) {
        log.info("[ExternalLlmClient] Отправка запроса к внешнему LLM-провайдеру: {}", PROVIDER_NAME);

        if (providerConfig == null || providerConfig.getApiKey() == null || providerConfig.getApiKey().isBlank()) {
            log.warn("[ExternalLlmClient] API-ключ не настроен в переменных окружения. Имитируется ошибка внешнего провайдера.");
            throw new IllegalStateException("API ключ для внешнего провайдера OpenAI не задан");
        }

        try {
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);
            headers.setBearerAuth(providerConfig.getApiKey());

            Map<String, Object> message = Map.of(
                    "role", "user",
                    "content", request.prompt()
            );

            Map<String, Object> body = Map.of(
                    "model", "gpt-3.5-turbo",
                    "messages", List.of(message),
                    "temperature", request.temperature(),
                    "max_tokens", request.maxTokens()
            );

            HttpEntity<Map<String, Object>> entity = new HttpEntity<>(body, headers);
            ResponseEntity<Map> response = restTemplate.postForEntity(providerConfig.getBaseUrl(), entity, Map.class);

            if (response.getStatusCode().is2xxSuccessful() && response.getBody() != null) {
                List<?> choices = (List<?>) response.getBody().get("choices");
                if (choices != null && !choices.isEmpty()) {
                    Map<?, ?> firstChoice = (Map<?, ?>) choices.get(0);
                    Map<?, ?> responseMessage = (Map<?, ?>) firstChoice.get("message");
                    String content = (String) responseMessage.get("content");
                    return LlmResponse.success(content);
                }
            }
            throw new RuntimeException("Пустой ответ от внешнего LLM-провайдера");
        } catch (Exception ex) {
            log.error("[ExternalLlmClient] Ошибка вызова внешнего API: {}", ex.getMessage());
            throw new RuntimeException("Сбой при обращении к внешнему провайдеру: " + ex.getMessage(), ex);
        }
    }

    @Override
    public String providerName() {
        return PROVIDER_NAME;
    }
}
