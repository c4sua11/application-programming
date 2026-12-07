package com.bank.classification.service;

import com.bank.classification.dto.ClassificationResponseDto;
import com.bank.classification.dto.CustomerRequestDto;
import com.bank.classification.dto.LlmRequest;
import com.bank.classification.dto.LlmResponse;
import com.bank.classification.llm.AiGateway;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
class RequestClassificationServiceTest {

    @Mock
    private AiGateway aiGateway;

    @InjectMocks
    private RequestClassificationService classificationService;

    @Test
    @DisplayName("Успешная классификация обращения по кредитам")
    void shouldClassifyCreditsSuccessfully() {
        // Given
        CustomerRequestDto requestDto = new CustomerRequestDto("Хочу оформить ипотеку под сниженный процент");
        String mockLlmOutput = "CATEGORY: CREDITS\nEXPLANATION: Запрос связан с ипотечным кредитованием";
        when(aiGateway.generate(any(LlmRequest.class))).thenReturn(LlmResponse.success(mockLlmOutput));

        // When
        ClassificationResponseDto result = classificationService.classifyRequest(requestDto);

        // Then
        assertNotNull(result);
        assertEquals("CREDITS", result.category());
        assertEquals("Запрос связан с ипотечным кредитованием", result.explanation());
        assertFalse(result.isFallback());
        verify(aiGateway, times(1)).generate(any(LlmRequest.class));
    }

    @Test
    @DisplayName("Успешная классификация обращения по картам")
    void shouldClassifyCardsSuccessfully() {
        // Given
        CustomerRequestDto requestDto = new CustomerRequestDto("Потерял пластиковую карту, заблокируйте ее срочно");
        String mockLlmOutput = "CATEGORY: CARDS\nEXPLANATION: Клиент сообщает об утере банковской карты";
        when(aiGateway.generate(any(LlmRequest.class))).thenReturn(LlmResponse.success(mockLlmOutput));

        // When
        ClassificationResponseDto result = classificationService.classifyRequest(requestDto);

        // Then
        assertEquals("CARDS", result.category());
        assertEquals("Клиент сообщает об утере банковской карты", result.explanation());
        assertFalse(result.isFallback());
    }

    @Test
    @DisplayName("Корректная обработка Fallback-ответа от AiGateway")
    void shouldHandleFallbackFromAiGateway() {
        // Given
        CustomerRequestDto requestDto = new CustomerRequestDto("Где мой перевод через СБП?");
        String fallbackOutput = "CATEGORY: UNKNOWN\nEXPLANATION: Внешний сервис недоступен, запрос направлен оператору";
        when(aiGateway.generate(any(LlmRequest.class))).thenReturn(LlmResponse.fallback(fallbackOutput));

        // When
        ClassificationResponseDto result = classificationService.classifyRequest(requestDto);

        // Then
        assertTrue(result.isFallback());
        assertEquals("UNKNOWN", result.category());
        assertEquals("Внешний сервис недоступен, запрос направлен оператору", result.explanation());
    }

    @Test
    @DisplayName("Выброс исключения при пустом тексте обращения")
    void shouldThrowExceptionWhenRequestTextIsBlank() {
        // Given
        CustomerRequestDto emptyRequest = new CustomerRequestDto("   ");

        // When & Then
        IllegalArgumentException ex = assertThrows(
                IllegalArgumentException.class,
                () -> classificationService.classifyRequest(emptyRequest)
        );
        assertEquals("Текст обращения клиента обязателен для заполнения", ex.getMessage());
        verifyNoInteractions(aiGateway);
    }
}
