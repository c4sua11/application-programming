package com.bank.classification.dto;

public record LlmResponse(
        String text,
        boolean isFallback
) {
    public static LlmResponse success(String text) {
        return new LlmResponse(text, false);
    }

    public static LlmResponse fallback(String message) {
        return new LlmResponse(message, true);
    }
}
