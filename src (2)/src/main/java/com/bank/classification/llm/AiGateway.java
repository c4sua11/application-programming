package com.bank.classification.llm;

import com.bank.classification.config.LlmProperties;
import com.bank.classification.dto.LlmRequest;
import com.bank.classification.dto.LlmResponse;
import io.micrometer.core.instrument.MeterRegistry;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;

/**
 * AI Gateway: единая точка входа для работы со всеми моделями.
 * Реализует:
 * 1. Маршрутизацию на активного провайдера из application.yml.
 * 2. Учет метрик обращений (Observability).
 * 3. Fallback стратегию при сбоях основного провайдера.
 * 4. Безопасное логирование без раскрытия чувствительных данных (PII/ключи).
 */
@Component
public class AiGateway {

    private static final Logger log = LoggerFactory.getLogger(AiGateway.class);

    private final Map<String, LlmClient> clients;
    private final LlmProperties properties;
    private final MeterRegistry meterRegistry;

    public AiGateway(List<LlmClient> clientList, LlmProperties properties, MeterRegistry meterRegistry) {
        this.clients = clientList.stream()
                .collect(Collectors.toMap(LlmClient::providerName, Function.identity()));
        this.properties = properties;
        this.meterRegistry = meterRegistry;
    }

    public LlmResponse generate(LlmRequest request) {
        String activeProvider = properties.getActiveProvider();
        LlmClient client = clients.get(activeProvider);

        if (client == null) {
            log.error("[AiGateway] Неизвестный LLM провайдер: {}", activeProvider);
            throw new IllegalStateException("LLM провайдер не найден в реестре: " + activeProvider);
        }

        try {
            log.info("[AiGateway] Отправка запроса провайдеру: {}", activeProvider);
            LlmResponse response = client.generate(request);

            meterRegistry.counter("llm.requests", "provider", activeProvider, "status", "success").increment();
            return response;
        } catch (Exception ex) {
            meterRegistry.counter("llm.requests", "provider", activeProvider, "status", "error").increment();
            log.warn("[AiGateway] Сбой при вызове провайдера [{}]: {}. Активируется Fallback стратегия.",
                    activeProvider, ex.getMessage());

            return executeFallback(request, ex);
        }
    }

    private LlmResponse executeFallback(LlmRequest request, Exception rootCause) {
        // Если упал внешний провайдер, пробуем переключиться на внутреннюю аварийную модель "internal"
        LlmClient fallbackClient = clients.get("internal");
        if (fallbackClient != null && !"internal".equals(properties.getActiveProvider())) {
            try {
                log.info("[AiGateway] Переключение на резервный внутренний провайдер 'internal'");
                LlmResponse internalResponse = fallbackClient.generate(request);
                meterRegistry.counter("llm.requests", "provider", "internal", "status", "fallback_success").increment();
                return new LlmResponse(internalResponse.text(), true);
            } catch (Exception internalEx) {
                log.error("[AiGateway] Резервный провайдер также завершился с ошибкой: {}", internalEx.getMessage());
            }
        }

        // Если все провайдеры недоступны — возвращаем безопасный заглушечный ответ
        return LlmResponse.fallback(
                "CATEGORY: UNKNOWN\nEXPLANATION: Сервисы классификации временно недоступны. Запрос передан на ручную обработку."
        );
    }
}
