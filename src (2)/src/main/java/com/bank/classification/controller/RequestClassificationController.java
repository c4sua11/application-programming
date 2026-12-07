package com.bank.classification.controller;

import com.bank.classification.dto.ClassificationResponseDto;
import com.bank.classification.dto.CustomerRequestDto;
import com.bank.classification.service.RequestClassificationService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

/**
 * REST-контроллер приема и маршрутизации клиентских обращений.
 * Соблюдает правило: Контроллер не содержит бизнес-логики и не обращается к LLM напрямую.
 */
@RestController
@RequestMapping("/api/v1/requests")
public class RequestClassificationController {

    private static final Logger log = LoggerFactory.getLogger(RequestClassificationController.class);
    private final RequestClassificationService classificationService;

    public RequestClassificationController(RequestClassificationService classificationService) {
        this.classificationService = classificationService;
    }

    @PostMapping("/classify")
    public ResponseEntity<ClassificationResponseDto> classify(@RequestBody CustomerRequestDto requestDto) {
        log.info("[RequestClassificationController] Получен входящий запрос на классификацию");
        ClassificationResponseDto response = classificationService.classifyRequest(requestDto);
        return ResponseEntity.ok(response);
    }

    @ExceptionHandler(IllegalArgumentException.class)
    public ResponseEntity<Map<String, String>> handleValidationError(IllegalArgumentException ex) {
        log.warn("[RequestClassificationController] Ошибка валидации: {}", ex.getMessage());
        return ResponseEntity.badRequest().body(Map.of(
                "error", "Ошибка валидации входных данных",
                "message", ex.getMessage()
        ));
    }
}
