package com.bank.classification.llm;

import com.bank.classification.dto.LlmRequest;
import com.bank.classification.dto.LlmResponse;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

import java.util.Locale;

/**
 * Внутренняя легковесная модель / заглушка.
 * Используется как резервный провайдер (fallback) или для локального тестирования без внешних API.
 */
@Component
public class InternalLlmClient implements LlmClient {

    private static final Logger log = LoggerFactory.getLogger(InternalLlmClient.class);
    private static final String PROVIDER_NAME = "internal";

    @Override
    public LlmResponse generate(LlmRequest request) {
        log.info("[InternalLlmClient] Обработка запроса внутренней моделью. Длина промпта: {} символов",
                request.prompt() != null ? request.prompt().length() : 0);

        String customerText = extractCustomerText(request.prompt()).toLowerCase(Locale.ROOT);
        String predictedCategory;
        String explanation;

        // Эмуляция работы быстрой внутренней классификационной модели
        if (containsAny(customerText, "кредит", "ипотек", "процент", "займ", "задолжен")) {
            predictedCategory = "CREDITS";
            explanation = "Обнаружены ключевые слова кредитных продуктов";
        } else if (containsAny(customerText, "карт", "пин", "pin", "cvv", "пластик")) {
            predictedCategory = "CARDS";
            explanation = "Обнаружены ключевые слова карточных продуктов";
        } else if (containsAny(customerText, "перевод", "сбп", "транзакц", "отправил", "зачислен")) {
            predictedCategory = "TRANSFERS";
            explanation = "Обнаружены маркеры платежных транзакций и переводов";
        } else {
            predictedCategory = "UNKNOWN";
            explanation = "Тематика неоднозначна, требуется ручная маршрутизация оператором";
        }

        String rawOutput = String.format("CATEGORY: %s\nEXPLANATION: %s", predictedCategory, explanation);
        return LlmResponse.success(rawOutput);
    }

    private String extractCustomerText(String prompt) {
        if (prompt == null) {
            return "";
        }
        String marker = "Обращение клиента:";
        int idx = prompt.lastIndexOf(marker);
        if (idx >= 0) {
            return prompt.substring(idx + marker.length());
        }
        return prompt;
    }

    private boolean containsAny(String text, String... keywords) {
        for (String keyword : keywords) {
            if (text.contains(keyword)) {
                return true;
            }
        }
        return false;
    }

    @Override
    public String providerName() {
        return PROVIDER_NAME;
    }
}
