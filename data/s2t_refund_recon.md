# S2T: вітрина звірки повернень

Згенеровано скілом `s2t` 0.1 (17.12) з `context/data_context.md`. Поля джерел вигадані Claude, правила продукту справжні.

**Ціль:** `mart_refund_recon`, вітрина для звірки заявок з реєстром банку (WBS-04.1, WBS-04.2).
**Зерно:** одна строка = одна заявка на повернення (один квиток, FR-17).
**Зʼєднання:** SRC-01 заявки LEFT JOIN SRC-02 оплати за `order_id`, далі LEFT JOIN SRC-03 реєстр банку за `payment_txn_id = original_txn_id` (Q-45). LEFT, бо заявка без рядка банку це саме те, що шукає звірка.

## Мапінг

| Поле цілі | Тип | Джерело | Правило трансформації | Nullable (чому) | Джерело правила |
|---|---|---|---|---|---|
| order_id | string | SRC-01.order_id | як є | ні | FR-17 |
| request_status | string | SRC-01.status | словник 1 | ні | ST-01, ST-02 |
| channel | string | SRC-01.channel | словник 2 | ні | FR-02, FR-04, FR-16 |
| refund_type | string | SRC-01.refund_type | словник 3 | ні | BR-03, BR-05, FR-08 |
| is_partner_sale | boolean | SRC-02.partner_id | `partner_id IS NOT NULL` | ні | BR-15, BR-16 |
| paid_amount | decimal(12,2) | SRC-02.paid_amount | як є | ні | BR-05 |
| withheld_pct | decimal(5,2) | SRC-01.withheld_pct | як є | так: для `carrier_cancel` і `manual` відсоток не застосовується | BR-05, BR-08 |
| expected_refund | decimal(12,2) | обчислюване | `voluntary`: paid_amount × (1 − withheld_pct / 100); `carrier_cancel`: paid_amount; `manual`: SRC-01.refund_amount | ні | BR-05, BR-08, BR-03, FR-08; округлення Q-46 |
| our_refund_amount | decimal(12,2) | SRC-01.refund_amount | як є | ні | |
| currency | char(3) | SRC-02.currency | як є, верхній регістр | ні | |
| request_created_at | timestamp UTC | SRC-01.created_at | у UTC | ні | |
| cancelled_at | timestamp UTC | SRC-01.cancelled_at | у UTC | так: заявка ще в «заявка на анулювання» | FR-05, FR-07 |
| payment_txn_id | string | SRC-02.payment_txn_id | як є | ні | FR-11 |
| bank_ref | string | SRC-03.bank_ref | як є | так: банк ще не повернув рядок | |
| bank_status | string | SRC-03.bank_status | словник 4 | так: те саме | |
| bank_amount | decimal(12,2) | SRC-03.amount | рядок → число: прибрати пробіли, кома → крапка | так: те саме | |
| bank_currency | char(3) | SRC-03.currency | як є, верхній регістр | так: те саме | DQ-06 |
| reversal_type | string | SRC-03.reversal_type | `FULL` → `full`, `PARTIAL` → `partial` | так: те саме | FR-11 |
| bank_processed_at | timestamp UTC | SRC-03.processed_at | розібрати `DD.MM.YYYY HH:MM`, з часу банку в UTC | так: те саме | часовий пояс банку Q-49 |
| card_mask | string | SRC-03.card_mask | як є, після перевірки DQ-07 | так: те саме | BR-02: потрібна, щоб показати, що гроші пішли на ту саму картку |
| working_days_since_cancel | int | обчислюване | робочі дні між cancelled_at і bank_processed_at або сьогодні | так: заявку ще не анульовано | BR-06, BR-19; календар робочих днів Q-50 |
| recon_result | string | обчислюване | правила з плану звірки, рівні 1–5 | ні | `data/recon_plan_refund.md` |

## Словники

| № | Джерело | Значення джерела | Значення цілі |
|---|---|---|---|
| 1 | SRC-01.status | `cancel_request` / `cancelled` | `заявка на анулювання` / `анульовано` (як у ST-01, ST-02) |
| 2 | SRC-01.channel | `cabinet` / `site_point` / `support` | `кабінет` / `пункт на сайті` / `підтримка` |
| 3 | SRC-01.refund_type | `voluntary` / `carrier_cancel` / `manual` | `добровільне` / `скасування рейсу` / `ручна обробка` |
| 4 | SRC-03.bank_status | `DONE` / `REJECTED` / `PENDING` | `виконано` / `відхилено` / `в обробці` |

## Що не беремо і чому

| Поле | Чому |
|---|---|
| passenger_phone, passenger_email, passenger_name | PII; для звірки досить order_id. Групування квитків (FR-17) звірці не потрібне |
| created_by, reason | операційні поля підтримки, звірці з банком не потрібні |

## Відкриті питання

| ID | Питання | Адресат |
|---|---|---|
| Q-45 | Ключ, за яким банк повертає рядки (наявне в Data Context) | Tech Lead |
| Q-46 | Округлення суми після утримання (наявне) | Фінанси |
| Q-49 *(пропозиція)* | У якому часовому поясі банк пише processed_at? | Tech Lead |
| Q-50 *(пропозиція)* | Який календар робочих днів для BR-06 і BR-19: банку чи наш, з якими святами? | Фінанси |
