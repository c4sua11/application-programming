package com.bank.classification.llm;

import com.bank.classification.dto.LlmRequest;
import com.bank.classification.dto.LlmResponse;

public interface LlmClient {
    LlmResponse generate(LlmRequest request);
    String providerName();
}
