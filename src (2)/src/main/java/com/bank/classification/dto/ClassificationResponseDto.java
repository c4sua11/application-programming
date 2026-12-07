package com.bank.classification.dto;

public record ClassificationResponseDto(
        String category,
        String explanation,
        boolean isFallback
) {}
