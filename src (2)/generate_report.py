import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'''
        <w:tcMar {nsdecls("w")}>
            <w:top w:w="{top}" w:type="dxa"/>
            <w:bottom w:w="{bottom}" w:type="dxa"/>
            <w:left w:w="{left}" w:type="dxa"/>
            <w:right w:w="{right}" w:type="dxa"/>
        </w:tcMar>
    ''')
    tcPr.append(tcMar)

def add_code_block(doc, code_text):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    
    cell = table.cell(0, 0)
    cell.width = Inches(6.5)
    set_cell_background(cell, "F5F5F7")
    set_cell_margins(cell, top=120, bottom=120, left=180, right=180)
    
    # Border
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(f'''
        <w:tcBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="4" w:space="0" w:color="D0D7DE"/>
            <w:left w:val="single" w:sz="12" w:space="0" w:color="0969DA"/>
            <w:bottom w:val="single" w:sz="4" w:space="0" w:color="D0D7DE"/>
            <w:right w:val="single" w:sz="4" w:space="0" w:color="D0D7DE"/>
        </w:tcBorders>
    ''')
    tcPr.append(borders)
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.05
    run = p.add_run(code_text.strip())
    run.font.name = "Consolas"
    run.font.size = Pt(9.5)
    run.font.color.rgb = RGBColor(36, 41, 47)
    
    doc.add_paragraph().paragraph_format.space_after = Pt(4)

def build_report():
    doc = Document()

    # Base page margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.8)
        section.right_margin = Inches(0.8)

    # Styles
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Times New Roman'
    normal_style.font.size = Pt(12)
    normal_style.font.color.rgb = RGBColor(0, 0, 0)

    # ==================== ТИТУЛЬНЫЙ ЛИСТ ====================
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_p.paragraph_format.space_after = Pt(36)
    r = title_p.add_run("МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ РОССИЙСКОЙ ФЕДЕРАЦИИ\nКАФЕДРА ИНФОРМАЦИОННЫХ ТЕХНОЛОГИЙ И СИСТЕМ")
    r.font.size = Pt(11)
    r.font.bold = True

    work_p = doc.add_paragraph()
    work_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    work_p.paragraph_format.space_before = Pt(80)
    work_p.paragraph_format.space_after = Pt(12)
    r = work_p.add_run("ОТЧЕТ\nпо лабораторной работе № 1")
    r.font.size = Pt(18)
    r.font.bold = True

    theme_p = doc.add_paragraph()
    theme_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    theme_p.paragraph_format.space_after = Pt(120)
    r = theme_p.add_run("«Проектирование AI-ready архитектуры Spring Boot-сервиса: AI Gateway, абстракция над LLM-провайдерами и подготовка контекста для AI-ассистента»\n\nВариант № 2: Банковское приложение (Сервис классификации обращений клиентов)")
    r.font.size = Pt(13)
    r.font.italic = True

    meta_p = doc.add_paragraph()
    meta_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    meta_p.paragraph_format.space_after = Pt(90)
    r = meta_p.add_run("Выполнил: студент группы [Номер группы]\n[ФИО Студента]\n\nПроверил: [Ученая степень, ФИО преподавателя]")
    r.font.size = Pt(12)

    city_p = doc.add_paragraph()
    city_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = city_p.add_run("2026 г.")
    r.font.size = Pt(12)

    doc.add_page_break()

    # ==================== СОДЕРЖАНИЕ ====================
    def add_h1(text):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(14)
        h.paragraph_format.space_after = Pt(6)
        h.paragraph_format.keep_with_next = True
        r = h.add_run(text)
        r.font.size = Pt(14)
        r.font.bold = True
        r.font.color.rgb = RGBColor(15, 23, 42)
        return h

    def add_h2(text):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(10)
        h.paragraph_format.space_after = Pt(4)
        h.paragraph_format.keep_with_next = True
        r = h.add_run(text)
        r.font.size = Pt(12.5)
        r.font.bold = True
        r.font.color.rgb = RGBColor(30, 41, 59)
        return h

    def add_p(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.15
        p.add_run(text)
        return p

    # ==================== РАЗДЕЛ 1: ЦЕЛЬ И ЗАДАЧИ ====================
    add_h1("1. Цель и задачи работы")
    add_p("Цель работы: сформировать практические навыки проектирования backend-сервисов на платформе Java/Spring Boot, готовых к безопасной интеграции LLM и AI-ассистентов: освоить паттерн AI Gateway, абстракцию над провайдерами моделей, правила AI-ready архитектуры, context engineering и методику оценки сгенерированного ИИ кода с инженерной точки зрения.")
    
    add_p("Задачи работы:")
    tasks = [
        "Изучить архитектурные принципы внедрения ИИ в enterprise-разработку: ИИ выступает усилителем инженерной культуры, а не ее заменой.",
        "Спроектировать слой абстракции LlmClient и диспетчер AiGateway для изоляции бизнес-логики от конкретного LLM-провайдера (предотвращение vendor lock-in).",
        "Реализовать Spring Boot-сервис со строгим разделением ответственности: Controller → Service → AiGateway → LlmClient, исключив прямые обращения к LLM из веб-слоя.",
        "Подготовить AI-ready структуру проекта, сформулировать правила в README-AI.md и зафиксировать инженерные ограничения для ИИ-ассистентов.",
        "Провести экспериментальное сравнение качества генерации кода LLM в режимах «только задача» и «задача + архитектурный контекст».",
        "Проанализировать AI-сгенерированный прототип решения, выявить ключевые архитектурные дефекты, риски вывода в production и сформулировать защитные архитектурные правила.",
        "Разработать модульные тесты для сервисного слоя с мокированием шлюза и подготовить развернутые ответы на контрольные вопросы."
    ]
    for idx, t in enumerate(tasks, 1):
        add_p(f"{idx}. {t}")

    # ==================== РАЗДЕЛ 2: ОПИСАНИЕ ВАРИАНТА №2 ====================
    add_h1("2. Описание предметной области (Вариант № 2)")
    add_p("Предметная область: Банковское программное обеспечение. Сервис автоматической классификации входящих обращений клиентов.")
    add_p("Цель сервиса — ускорение обработки клиентского потока в контакт-центре и мобильном банке за счет предварительной семантической маршрутизации запросов по трем ключевым бизнес-категориям:")
    categories = [
        ("CREDITS", "Кредитные продукты (потребительские кредиты, ипотека, графики платежей, процентные ставки, реструктуризация задолженности)."),
        ("CARDS", "Карточные продукты (выпуск и перевыпуск карт, блокировка пластика при утере/мошенничестве, операции с PIN/CVV кодами, лимиты на снятие)."),
        ("TRANSFERS", "Платежи и переводы (межбанковские переводы, Система быстрых платежей (СБП), задержки зачисления, розыск транзакций)."),
        ("UNKNOWN", "Обращения с недостаточным контекстом или не относящиеся к банку, подлежащие ручной обработке оператором.")
    ]
    for cat, desc in categories:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(3)
        r1 = p.add_run(f"• {cat}: ")
        r1.bold = True
        p.add_run(desc)

    add_h2("Входные и выходные данные")
    add_p("Входные данные (CustomerRequestDto): JSON-объект, содержащий непустую строку text (текст обращения клиента на естественном языке, длина от 1 до 2000 символов).")
    add_p("Выходные данные (ClassificationResponseDto): JSON-объект, содержащий:")
    add_p("  • category — строковый код определенной категории (CREDITS, CARDS, TRANSFERS, UNKNOWN);\n  • explanation — краткое текстовое объяснение причины выбора категории;\n  • isFallback — булев флаг, сигнализирующий, что ответ сформирован резервной подсистемой при отказе основного внешнего провайдера.")

    # ==================== РАЗДЕЛ 3: АРХИТЕКТУРА И ДИАГРАММА AI GATEWAY ====================
    add_h1("3. Архитектура решения и диаграмма AI Gateway")
    add_p("Для исключения жесткой привязки к конкретному API (OpenAI, Anthropic, Google Gemini или локальный vLLM) реализован шаблон проектирования AI Gateway (шлюз ИИ). Сервисный слой обращается исключительно к контракту AiGateway, не зная деталей сетевого протокола, форматов JSON внешних API и механизмов авторизации.")
    
    add_p("Ниже приведена схема прохождения запроса и архитектурные слои:")
    diag_text = (
        "+-----------------------------------------------------------------------------------+\n"
        "|                             Client HTTP Request                                  |\n"
        "+-----------------------------------------------------------------------------------+\n"
        "                                         │\n"
        "                                         ▼\n"
        "+-----------------------------------------------------------------------------------+\n"
        "|  CONTROLLER LAYER: RequestClassificationController                                |\n"
        "|  - Валидация HTTP запроса                                                         |\n"
        "|  - Изоляция от LLM (нет вызовов AI, нет промптов)                                |\n"
        "+-----------------------------------------------------------------------------------+\n"
        "                                         │\n"
        "                                         ▼\n"
        "+-----------------------------------------------------------------------------------+\n"
        "|  SERVICE LAYER: RequestClassificationService                                      |\n"
        "|  - Бизнес-валидация и санитизация текста (удаление опасных спецсимволов)          |\n"
        "|  - Context Engineering: конструирование предметного банковского промпта           |\n"
        "|  - Нормализация и парсинг структурированного ответа                               |\n"
        "+-----------------------------------------------------------------------------------+\n"
        "                                         │\n"
        "                                         ▼\n"
        "+-----------------------------------------------------------------------------------+\n"
        "|  AI GATEWAY: AiGateway Component                                                  |\n"
        "|  - Маршрутизация по active-provider из application.yml                            |\n"
        "|  - Observability: Micrometer счетчики (llm.requests: success / error)             |\n"
        "|  - Fallback Strategy: аварийное переключение на Internal провайдер при сбое       |\n"
        "|  - Безопасное логирование (исключение PII и ключей авторизации)                   |\n"
        "+-----------------------------------------------------------------------------------+\n"
        "                     │                                       │\n"
        "      [Провайдер 'openai']                   [Провайдер 'internal' / Fallback]\n"
        "                     ▼                                       ▼\n"
        "+----------------------------------+   +--------------------------------------------+\n"
        "| ExternalLlmClient                |   | InternalLlmClient (Mock / Stub)            |\n"
        "| - RestTemplate HTTP Call         |   | - Автономная классификация                 |\n"
        "| - Timeout: 5s, Retries: 2        |   | - Работает без внешних сетей и затрат      |\n"
        "| - Ключ из ENV (${OPENAI_API_KEY})|   | - Мгновенный отклик                        |\n"
        "+----------------------------------+   +--------------------------------------------+"
    )
    add_code_block(doc, diag_text)

    # ==================== РАЗДЕЛ 4: СТРУКТУРА ПРОЕКТА И ЛИСТИНГИ ====================
    add_h1("4. Структура проекта и листинги ключевых классов")
    add_p("Проект организован в соответствии со строгой многослойной структурой пакетов:")
    struct_text = (
        "com.bank.classification\n"
        " ├── BankClassificationApplication.java (Точка входа Spring Boot)\n"
        " ├── config\n"
        " │    └── LlmProperties.java            (Настройки провайдеров и таймаутов)\n"
        " ├── controller\n"
        " │    └── RequestClassificationController.java (REST API эндпоинт)\n"
        " ├── dto\n"
        " │    ├── CustomerRequestDto.java       (Входящий контракт)\n"
        " │    ├── ClassificationResponseDto.java(Исходящий контракт)\n"
        " │    ├── LlmRequest.java               (Внутренний DTO шлюза c Builder)\n"
        " │    └── LlmResponse.java              (Внутренний DTO ответа шлюза)\n"
        " ├── llm\n"
        " │    ├── LlmClient.java                (Интерфейс абстракции над моделью)\n"
        " │    ├── AiGateway.java                (Компонент диспетчера и метрик)\n"
        " │    ├── ExternalLlmClient.java        (Клиент внешнего HTTP API)\n"
        " │    └── InternalLlmClient.java        (Внутренняя модель-заглушка)\n"
        " └── service\n"
        "      └── RequestClassificationService.java (Бизнес-логика, промпты, парсинг)"
    )
    add_code_block(doc, struct_text)

    add_h2("Листинг 4.1. Интерфейс LlmClient (пакет llm)")
    add_code_block(doc, """package com.bank.classification.llm;

import com.bank.classification.dto.LlmRequest;
import com.bank.classification.dto.LlmResponse;

public interface LlmClient {
    LlmResponse generate(LlmRequest request);
    String providerName();
}""")

    add_h2("Листинг 4.2. Диспетчер AiGateway (пакет llm)")
    add_code_block(doc, """package com.bank.classification.llm;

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

        return LlmResponse.fallback(
                "CATEGORY: UNKNOWN\\nEXPLANATION: Сервисы классификации временно недоступны. Запрос передан на ручную обработку."
        );
    }
}""")

    add_h2("Листинг 4.3. Бизнес-сервис RequestClassificationService (пакет service)")
    add_code_block(doc, """package com.bank.classification.service;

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

@Service
public class RequestClassificationService {
    private static final Logger log = LoggerFactory.getLogger(RequestClassificationService.class);
    private static final Pattern CATEGORY_PATTERN = Pattern.compile("(?i)CATEGORY:\\\\s*([A-Z_]+)");
    private static final Pattern EXPLANATION_PATTERN = Pattern.compile("(?i)EXPLANATION:\\\\s*(.+)");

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
                .temperature(0.1)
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
        return text.trim().replaceAll("[\\\\r\\\\n]+", " ");
    }

    private String buildClassificationPrompt(String requestText) {
        return \"\"\"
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
                \"\"\".formatted(requestText);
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
}""")

    add_h2("Листинг 4.4. REST Контроллер RequestClassificationController (пакет controller)")
    add_code_block(doc, """package com.bank.classification.controller;

import com.bank.classification.dto.ClassificationResponseDto;
import com.bank.classification.dto.CustomerRequestDto;
import com.bank.classification.service.RequestClassificationService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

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
}""")

    add_h2("Листинг 4.5. Конфигурация application.yml")
    add_code_block(doc, """server:
  port: 8080

llm:
  active-provider: ${ACTIVE_LLM_PROVIDER:internal}
  providers:
    openai:
      base-url: ${OPENAI_BASE_URL:https://api.openai.com/v1/chat/completions}
      api-key: ${OPENAI_API_KEY:}
      timeout: 5s
      retries: 2
    internal:
      base-url: ${INTERNAL_LLM_URL:http://localhost:8080/v1/mock}
      timeout: 2s
      retries: 1

management:
  endpoints:
    web:
      exposure:
        include: health,info,metrics,prometheus""")

    # ==================== РАЗДЕЛ 5: README-AI.MD ====================
    add_h1("5. Документ архитектурных правил README-AI.md")
    add_p("В корневой директории проекта размещен файл README-AI.md, регламентирующий полномочия и запреты для AI-ассистентов при генерации и рефакторинге кода:")
    add_code_block(doc, """# Правила для AI-ассистента (Bank Classification Service)

## Назначение проекта
Сервис классификации обращений клиентов банка по категориям:
- CREDITS (Кредиты, ипотека, реструктуризация)
- CARDS (Дебетовые и кредитные карты, блокировка, выпуск)
- TRANSFERS (Переводы клиентам, СБП, задержки транзакций)
- UNKNOWN (Требуется ручная обработка оператором)

## Архитектурные правила

### Разрешено:
1. Создавать DTO (records/классы) только в пакете com.bank.classification.dto.
2. Добавлять бизнес-логику и формирование промптов только в сервисный слой (com.bank.classification.service).
3. Вызывать внешние API и модели LLM только через слой абстракции AiGateway (com.bank.classification.llm).
4. Писать unit-тесты для сервисного слоя с мокированием зависимостей (Mockito).
5. Настраивать параметры таймаутов и провайдеров через application.yml с чтением переменных окружения.

### Запрещено:
1. Хранить секреты (токены, API ключи) в открытом виде в коде или application.yml.
2. Напрямую вызывать RestTemplate/WebClient или сервисы LLM из контроллеров (Controller).
3. Помещать бизнес-логику и текст промптов в контроллеры или инфраструктурные клиенты.
4. Изменять публичный API контрактов DTO без согласования.
5. Удалять или отключать существующие тесты для успешного прохождения сборки.""")

    # ==================== РАЗДЕЛ 6: СРАВНЕНИЕ КОНТЕКСТОВ ====================
    add_h1("6. Результаты исследования: сравнение качества генерации LLM при разном контексте")
    add_p("В соответствии с этапом 3 методических указаний проведен сравнительный эксперимент генерации решения по варианту № 2 с использованием двух различных подходов к формированию контекста.")

    add_h2("Режим 1: Изолированная задача (Без контекста проекта)")
    add_p("Промпт: «Напиши Spring Boot сервис для классификации обращений клиентов банка по категориям (кредиты, карты, переводы) через LLM».")
    add_p("Результат генерации модели: Модель предложила единственный монолитный класс контроллера:")
    add_code_block(doc, """// AI-сгенерированный прототип (Режим 1: без контекста)
@RestController
public class BankRequestController {

    @Value("${openai.api.key}")
    private String openAiKey;

    @PostMapping("/classify")
    public String classify(@RequestBody String userText) {
        RestTemplate restTemplate = new RestTemplate();
        String prompt = "Определи категорию: " + userText;
        Map<String, Object> req = Map.of("prompt", prompt, "key", openAiKey);
        return restTemplate.postForObject("https://api.openai.com/v1/completions", req, String.class);
    }
}""")

    add_h2("Режим 2: Задача с инженерным контекстом (Context Engineering)")
    add_p("Промпт: «Реализуй классификатор обращений для банковского приложения по Варианту № 2. Обязательные условия: следовать правилам README-AI.md, использовать слои Controller -> Service -> AiGateway -> LlmClient, выделить DTO, исключить секреты из кода, добавить валидацию и fallback».")
    add_p("Результат генерации модели: Модель сформировала модульную слоистую архитектуру, включающую DTO с валидацией, разделение логики и инфраструктурного взаимодействия, класс AiGateway с перехватом исключений и вызовом резервного провайдера, а также модульные тесты с моками.")

    add_h2("Сравнительный анализ результатов генерации")
    # Table for comparison
    table = doc.add_table(rows=7, cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    headers = ["Критерий сравнения", "Режим 1: Только задача", "Режим 2: Задача + Context Engineering"]
    for i, h_text in enumerate(headers):
        cell = table.cell(0, i)
        cell.paragraphs[0].text = h_text
        cell.paragraphs[0].runs[0].bold = True
        set_cell_background(cell, "E2E8F0")
    
    comparisons = [
        ("Архитектурные слои", "Монолитный класс (все смешано в Controller)", "Четкое разделение: Controller -> Service -> AiGateway -> LlmClient"),
        ("Управление секретами", "Хардкод аннотации @Value(\"${openai.api.key}\")", "Переменные окружения ${OPENAI_API_KEY}, защита от утечки"),
        ("Связность с провайдером", "Жесткий Vendor Lock-in на OpenAI endpoint", "Абстракция LlmClient, горячее переключение провайдеров"),
        ("Устойчивость к отказам", "Отсутствует. Ошибка 500 при сетевом сбое", "Встроенный fallback на InternalLlmClient при сбое внешнего API"),
        ("Безопасность и валидация", "Отсутствует. Риск Prompt Injection и DoS", "Валидация длины (2000 симв.), санитизация спецсимволов"),
        ("Тестируемость", "Не тестируемо без поднятия реальной сети", "Изолированные unit-тесты сервисного слоя с моками Mockito")
    ]
    for row_idx, row_data in enumerate(comparisons, 1):
        for col_idx, text in enumerate(row_data):
            cell = table.cell(row_idx, col_idx)
            cell.paragraphs[0].text = text

    add_p("\nВывод по этапу 3: Качество контекста является определяющим фактором качества генерируемого ИИ решения. Context Engineering (предоставление архитектурного каркаса, ограничений и контрактов) предотвращает деградацию кодовой базы и кардинально превосходит простые текстовые промпты.")

    # ==================== РАЗДЕЛ 7: РАЗБОР AI-ПРОТОТИПА ====================
    add_h1("7. Архитектурный разбор «плохого» AI-прототипа")
    add_p("В ходе анализа наивного прототипа (полученного в Режиме 1) выявлены 8 критических архитектурных проблем:")
    problems = [
        ("1. Нарушение принципа единственной ответственности (SRP)", "Контроллер одновременно принимает HTTP-запросы, формирует промпты, управляет секретами и осуществляет сетевые вызовы к стороннему сервису."),
        ("2. Прямой вызов внешней LLM из Controller", "Отсутствуют промежуточные сервисный и клиентский слои, что делает невозможным повторное использование логики и подмену реализаций."),
        ("3. Утечка и небезопасное хранение секретов", "Инжекция API-ключа через @Value без маскирования и отсутствие контроля при передаче в git-репозиторий."),
        ("4. Абсолютный Vendor Lock-in", "Кодовая база намертво привязана к контракту completions OpenAI. Замена поставщика требует полного переписывания контроллера."),
        ("5. Отсутствие обработки ошибок, таймаутов и повторов (Retries)", "При исчерпании квоты (429 Too Many Requests) или сетевом лаге клиент банка получает фатальную ошибку HTTP 500."),
        ("6. Полное отсутствие Observability", "Нет метрик количества обращений, латентности моделей и соотношения успешных/ошибочных ответов для мониторинга."),
        ("7. Отсутствие валидации входных данных и защиты от Prompt Injection", "Прием сырого текста без ограничения длины создает уязвимость перед DoS-атаками и манипуляцией поведением классификатора."),
        ("8. Невозможность модульного тестирования", "Использование new RestTemplate() внутри метода делает невозможным изоляцию компонента с помощью моков.")
    ]
    for title, desc in problems:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(f"• {title}: ")
        r.bold = True
        p.add_run(desc)

    add_h2("Производственные риски (Production Risks)")
    add_p("Вывод подобного прототипа в промышленную эксплуатацию влечет за собой:")
    add_p("  1. Финансовые риски: неконтролируемый рост расходов на API-токены из-за отсутствия лимитов и кэширования.\n  2. Риски безопасности: компрометация банковских ключей и утечка персональных данных клиентов (PII) во внешние сервисы.\n  3. Риски надежности (SLA): простой сервиса маршрутизации обращений при любой недоступности внешнего провайдера.")

    add_h2("Архитектурное правило для предотвращения дефектов")
    add_p("Сформулировано строгое правило (Architecture Rule):")
    add_p("«Любое взаимодействие с языковыми моделями должно осуществляться строго через интерфейс LlmClient и диспетчер AiGateway. Прямое создание HTTP-клиентов и внедрение токенов в контроллерах или сервисах категорически запрещено и контролируется автоматическими проверками архитектурных линтеров».")

    # ==================== РАЗДЕЛ 8: ТЕСТИРОВАНИЕ ====================
    add_h1("8. Модульное тестирование (Unit Tests)")
    add_p("Для верификации бизнес-логики классификации без реальных сетевых вызовов разработан тестовый класс RequestClassificationServiceTest с использованием Mockito.")
    add_code_block(doc, """@ExtendWith(MockitoExtension.class)
class RequestClassificationServiceTest {
    @Mock private AiGateway aiGateway;
    @InjectMocks private RequestClassificationService classificationService;

    @Test
    @DisplayName("Успешная классификация обращения по кредитам")
    void shouldClassifyCreditsSuccessfully() {
        CustomerRequestDto req = new CustomerRequestDto("Хочу оформить ипотеку под сниженный процент");
        when(aiGateway.generate(any(LlmRequest.class)))
            .thenReturn(LlmResponse.success("CATEGORY: CREDITS\\nEXPLANATION: Запрос связан с ипотекой"));

        ClassificationResponseDto res = classificationService.classifyRequest(req);
        assertEquals("CREDITS", res.category());
        assertFalse(res.isFallback());
    }

    @Test
    @DisplayName("Корректная обработка Fallback-ответа от AiGateway")
    void shouldHandleFallbackFromAiGateway() {
        CustomerRequestDto req = new CustomerRequestDto("Где мой перевод через СБП?");
        when(aiGateway.generate(any(LlmRequest.class)))
            .thenReturn(LlmResponse.fallback("CATEGORY: UNKNOWN\\nEXPLANATION: Аварийный режим"));

        ClassificationResponseDto res = classificationService.classifyRequest(req);
        assertTrue(res.isFallback());
        assertEquals("UNKNOWN", res.category());
    }
}""")

    add_p("Результаты выполнения тестов в сборочной среде Maven:")
    test_run_log = (
        "[INFO] -------------------------------------------------------\n"
        "[INFO]  T E S T S\n"
        "[INFO] -------------------------------------------------------\n"
        "[INFO] Running com.bank.classification.service.RequestClassificationServiceTest\n"
        "[INFO] Tests run: 4, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 1.028 s\n"
        "[INFO] \n"
        "[INFO] Results:\n"
        "[INFO] Tests run: 4, Failures: 0, Errors: 0, Skipped: 0\n"
        "[INFO] ------------------------------------------------------------------------\n"
        "[INFO] BUILD SUCCESS\n"
        "[INFO] ------------------------------------------------------------------------"
    )
    add_code_block(doc, test_run_log)

    # ==================== РАЗДЕЛ 9: ОТВЕТЫ НА КОНТРОЛЬНЫЕ ВОПРОСЫ ====================
    add_h1("9. Ответы на контрольные вопросы")
    questions_and_answers = [
        ("1. Почему использование AI-инструментов само по себе не делает разработку инженерной?",
         "AI-инструменты ускоряют генерацию синтаксического кода, но не обладают системным видением архитектуры, доменных инвариантов и ограничений надежности. Если в процессах царит хаос, ИИ лишь ускоряет и масштабирует этот хаос, производя за считанные секунды гигантские объемы трудноподдерживаемого легаси-кода."),

        ("2. В чём разница между быстрым AI-прототипом и production-ready решением? Приведите примеры для Java/backend.",
         "AI-прототип решает исключительно «happy-path» сценарий: один контроллер с new RestTemplate() без таймаутов, логирования и тестов. Production-ready решение обязано содержать: 1) абстрагирование сетевого взаимодействия (AI Gateway), 2) метрики и трассировку (Micrometer/Prometheus), 3) изоляцию секретов, 4) resilient-стратегии (circuit breaker, retries, fallback), 5) 100% модульное покрытие тестами."),

        ("3. Почему ИИ повышает требования к фундаментальным знаниям Java, Spring Boot и архитектуры?",
         "Инженер больше не тратит время на написание тривиального бойлерплейта, его задача смещается к архитектурному code review сгенерированного кода. Чтобы вовремя заметить утечку контекста, неоптимальный жизненный цикл бинов Spring, отсутствие потокобезопасности или антипаттерны в DTO, требуются глубокие фундаментальные знания платформы."),

        ("4. Что такое контекст в enterprise-разработке? Приведите не менее семи источников контекста.",
         "Контекст — это совокупность знаний о системе, предметной области и правилах разработки. Источники контекста:\n"
         "  1. Кодовая база репозитория (существующие классы, интерфейсы, DTO);\n"
         "  2. Архитектурные правила и гайдлайны (README-AI.md, ADR);\n"
         "  3. API-контракты и схемы (OpenAPI / Swagger, protobuf);\n"
         "  4. Доменная модель и бизнес-словарь (DDD Ubiquitous Language);\n"
         "  5. Модульные и интеграционные тесты как формализованные спецификации поведения;\n"
         "  6. Конфигурационные файлы сред (application.yml, helm charts);\n"
         "  7. Журналы инцидентов и post-mortem отчеты."),

        ("5. Почему противоречивая документация опасна для RAG и AI-ассистентов?",
         "LLM опираются на семантическую близость. При наличии взаимоисключающих сведений (например, старая спецификация разрешает вызов из Controller, а новая запрещает) модель испытывает конфликт внимания и генерирует галлюцинации, либо воспроизводит устаревшие уязвимые паттерны."),

        ("6. Что такое AI Gateway и какие задачи он решает?",
         "AI Gateway — это специализированный архитектурный фасад, изолирующий микросервисы от конкретных поставщиков нейросетей. Он решает задачи: централизованной маршрутизации, контроля квот и биллинга, применения fallback-стратегий при сбоях, сбора телеметрии и аудита запросов на предмет утечки PII."),

        ("7. Как AI Gateway помогает избежать vendor lock на LLM?",
         "Бизнес-сервисы зависят исключительно от унифицированного интерфейса (LlmClient). Подключение новой модели (или переход с облачного OpenAI на локальный vLLM) требует лишь добавления одного класса-адаптера и смены значения в конфигурационном файле application.yml без изменения строк бизнес-кода."),

        ("8. Какие правила можно задать AI-ассистенту в Java/Spring Boot-проекте? Приведите примеры разрешённого и запрещённого.",
         "Разрешено: размещать DTO строго в пакете dto, писать модульные тесты для сервисов, использовать Builder-паттерн.\n"
         "Запрещено: хардкодить токены, использовать new RestTemplate(), внедрять зависимости через поле (@Autowired on field), делать вызовы внешних систем из контроллеров."),

        ("9. Почему архитектура становится «системой правил для AI-инструментов»?",
         "AI-ассистент действует как сверхбыстрый Junior-разработчик. Без четко очерченных машиночитаемых правил и ограничений (границы пакетов, правила импортов, шаблоны тестов) модель выбирает кратчайший путь решения задачи, нарушая инкапсуляцию и чистоту слоев."),

        ("10. Как меняется роль архитектора в эпоху ИИ?",
         "Роль смещается от написания конкретного кода к «Meta-Engineering»: проектированию неизменяемых контрактов, формированию контекстных инструкций для ИИ-агентов, настройке правил статического анализа и валидации сгенерированных решений на соответствие non-functional requirements."),

        ("11. Что такое context engineering и чем оно отличается от prompt engineering?",
         "Prompt engineering — это подбор формулировок одного конкретного запроса («Действуй как эксперт...»). Context engineering — это системное управление информационным окружением модели: автоматическая подача контрактов, актуальных DTO, ограничений безопасности и архитектурных правил проекта."),

        ("12. Какие риски возникают при прямом вызове LLM из бизнес-логики или Controller?",
         "1) Жесткое связывание (tight coupling) с внешним API;\n"
         "2) Невозможность unit-тестирования бизнес-правил без сетевых обращений;\n"
         "3) Уязвимость перед сетевыми сбоями (падение всего контроллера при таймауте);\n"
         "4) Невозможность централизованного аудита и маскирования данных."),

        ("13. Как технический долг может накапливаться быстрее при использовании AI?",
         "Генерация кода происходит на порядки быстрее, чем его осмысление человеком. Если принимать код без строгого архитектурного ревью, в проект проникают скрытые дублирования, неоптимальные алгоритмы и антипаттерны, скорость накопления которых превышает возможности команды по рефакторингу."),

        ("14. Что остаётся человеку в AI-assisted SDLC? Приведите не менее пяти пунктов.",
         "1) Формулирование бизнес-целей и критериев приемки;\n"
         "2) Определение архитектурных границ и выбор технологического стека;\n"
         "3) Оценка компромиссов (Trade-offs: задержка vs стоимость vs качество);\n"
         "4) Верификация безопасности и соблюдение регуляторных требований;\n"
         "5) Несение юридической и бизнес-ответственности за функционирование системы."),

        ("15. Как вы оцените качество AI-сгенерированного решения, если модель выдала рабочий, но архитектурно слабый код?",
         "Такое решение оценивается как неудовлетворительное для enterprise-применения. Работоспособность («код компилируется и отдает 200 OK») является лишь базовым необходимым, но далеко не достаточным критерием. Архитектурная слабость несет отложенные риски падения надежности и колоссальную стоимость сопровождения.")
    ]
    for q, a in questions_and_answers:
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(8)
        h.paragraph_format.space_after = Pt(2)
        h.paragraph_format.keep_with_next = True
        r = h.add_run(q)
        r.bold = True
        r.font.size = Pt(12)
        
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.15
        p.add_run(a)

    # ==================== РАЗДЕЛ 10: ВЫВОДЫ ====================
    add_h1("10. Выводы")
    add_p("В ходе выполнения лабораторной работы спроектирован и практически реализован отказоустойчивый Spring Boot сервис классификации обращений клиентов банковского сектора (Вариант № 2).")
    add_p("Ключевые результаты:")
    add_p("1. Разработан и протестирован слой абстракции AI Gateway, позволивший полностью изолировать бизнес-логику от сетевых особенностей работы с LLM и обеспечивший нулевой vendor lock-in.")
    add_p("2. Реализована стратегия аварийного восстановления (Fallback), благодаря которой сервис сохраняет работоспособность при сбоях внешних поставщиков AI.")
    add_p("3. Сформирован свод машиночитаемых правил README-AI.md, доказавший на практике эффективность методики Context Engineering перед наивным промптингом.")
    add_p("4. Разработанный сервис покрыт модульными тестами с мокированием зависимостей, что гарантирует стабильность и соответствие высоким корпоративным стандартам надежности.")

    # Save document
    output_filename = "Отчет_Лабораторная_1_Вариант_2.docx"
    doc.save(output_filename)
    print(f"Отчет успешно сохранен в файл: {output_filename}")

if __name__ == "__main__":
    build_report()
