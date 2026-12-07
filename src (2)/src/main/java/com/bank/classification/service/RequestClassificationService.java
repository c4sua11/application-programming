package com.bank.classification.service;

import com.bank.classification.dto.ClassificationResponseDto;
import com.bank.classification.dto.CustomerRequestDto;
import com.bank.classification.dto.LlmRequest;
import com.bank.classification.dto.LlmResponse;
import com.bank.classification.llm.AiGateway;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Бизнес-сервис классификации обращений клиентов банка.
 * Вся бизнес-логика (валидация, конструирование промпта, парсинг и санитизация) сосредоточена здесь.
 */
@Service
public class RequestClassificationService {

    private static final Logger log = LoggerFactory.getLogger(RequestClassificationService.class);
    private static final Pattern CATEGORY_PATTERN = Pattern.compile("(?i)CATEGORY:\\s*([A-Z_]+)");
    private static final Pattern EXPLANATION_PATTERN = Pattern.compile("(?i)EXPLANATION:\\s*(.+)");

    private final AiGateway aiGateway;

    public RequestClassificationService(AiGateway aiGateway) {
        this.aiGateway = aiGateway;
    }

    public ClassificationResponseDto classifyRequest(CustomerRequestDto requestDto) {
        validate(requestDto);

        String sanitizedInput = sanitize(requestDto.text());
        String prompt = buildClassificationPrompt(sanitizedInput);

        LlmRequest llmRequest = LlmRequest.builder()
                .prompt(prompt)
                .temperature(0.1) // низкая температура для детерминированной классификации
                .maxTokens(150)
                .build();

        LlmResponse response = aiGateway.generate(llmRequest);
        return parseResponse(response);
    }

    private void validate(CustomerRequestDto requestDto) {
        if (requestDto == null || requestDto.text() == null || requestDto.text().isBlank()) {
            throw new IllegalArgumentException("Текст обращения клиента обязателен для заполнения");
        }
        if (requestDto.text().length() > 2000) {
            throw new IllegalArgumentException("Текст обращения превышает допустимый лимит (2000 символов)");
        }
    }

    private String sanitize(String text) {
        // Очистка от служебных управляющих символов и ограничение длины
        return text.trim().replaceAll("[\\r\\n]+", " ");
    }

    private String buildClassificationPrompt(String requestText) {
        return """
                Ты — экспертный модуль классификации обращений банковских клиентов.
                Классифицируй обращение строго по одной из категорий:
                - CREDITS: кредиты, потребительские займы, ипотека, процентные ставки, реструктуризация.
                - CARDS: выпуск/перевыпуск карт, блокировка пластика, CVV/PIN-коды, лимиты по картам.
                - TRANSFERS: денежные переводы между счетами, СБП, межбанковские транзакции, задержки зачисления.
                - UNKNOWN: обращение не относится к указанным категориям или данных недостаточно.

                Ответь строго в формате:
                CATEGORY: <КАКОВАЯ_КАТЕГОРИЯ>
                EXPLANATION: <Краткое обоснование в одно предложение>

                Обращение клиента:
                "%s"
                """.formatted(requestText);
    }

    private ClassificationResponseDto parseResponse(LlmResponse response) {
        String responseText = response.text() != null ? response.text() : "";

        String category = "UNKNOWN";
        String explanation = "Не удалось однозначно определить категорию";

        Matcher categoryMatcher = CATEGORY_PATTERN.matcher(responseText);
        if (categoryMatcher.find()) {
            category = categoryMatcher.group(1).trim().toUpperCase();
        }

        Matcher explanationMatcher = EXPLANATION_PATTERN.matcher(responseText);
        if (explanationMatcher.find()) {
            explanation = explanationMatcher.group(1).trim();
        }

        return new ClassificationResponseDto(category, explanation, response.isFallback());
    }
}
