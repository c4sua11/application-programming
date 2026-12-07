package com.bank.classification.llm;

import com.bank.classification.dto.LlmRequest;
import com.bank.classification.dto.LlmResponse;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertTrue;

class InternalLlmClientTest {

    private final InternalLlmClient client = new InternalLlmClient();

    private String wrapPrompt(String customerText) {
        return """
                Ты — экспертный модуль классификации обращений банковских клиентов.
                Классифицируй обращение строго по одной из категорий:
                - CREDITS: кредиты, потребительские займы, ипотека, процентные ставки, реструктуризация.
                - CARDS: выпуск/перевыпуск карт, блокировка пластика, CVV/PIN-коды, лимиты по картам.
                - TRANSFERS: денежные переводы между счетами, СБП, межбанковские транзакции, задержки зачисления.
                - UNKNOWN: обращение не относится к указанным категориям или данных недостаточно.

                Обращение клиента:
                "%s"
                """.formatted(customerText);
    }

    @Test
    @DisplayName("Игнорирует инструкцию промпта и классифицирует карту в CARDS")
    void shouldClassifyCardRequestCorrectlyInsideFullPrompt() {
        LlmRequest request = LlmRequest.builder()
                .prompt(wrapPrompt("Потерял пластиковую карту, заблокируйте её срочно"))
                .build();

        LlmResponse response = client.generate(request);
        assertTrue(response.text().contains("CATEGORY: CARDS"));
    }

    @Test
    @DisplayName("Игнорирует инструкцию промпта и классифицирует перевод в TRANSFERS")
    void shouldClassifyTransferRequestCorrectlyInsideFullPrompt() {
        LlmRequest request = LlmRequest.builder()
                .prompt(wrapPrompt("Отправил перевод через СБП, но деньги не дошли"))
                .build();

        LlmResponse response = client.generate(request);
        assertTrue(response.text().contains("CATEGORY: TRANSFERS"));
    }

    @Test
    @DisplayName("Игнорирует инструкцию промпта и классифицирует общий вопрос в UNKNOWN")
    void shouldClassifyGeneralRequestAsUnknownInsideFullPrompt() {
        LlmRequest request = LlmRequest.builder()
                .prompt(wrapPrompt("Подскажите график работы отделения в субботу"))
                .build();

        LlmResponse response = client.generate(request);
        assertTrue(response.text().contains("CATEGORY: UNKNOWN"));
    }

    @Test
    @DisplayName("Классифицирует ипотеку в CREDITS")
    void shouldClassifyCreditRequestCorrectlyInsideFullPrompt() {
        LlmRequest request = LlmRequest.builder()
                .prompt(wrapPrompt("Хочу оформить ипотеку под сниженный процент"))
                .build();

        LlmResponse response = client.generate(request);
        assertTrue(response.text().contains("CATEGORY: CREDITS"));
    }
}
