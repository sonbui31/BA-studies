# BA-DOCUMENT-RULE
## Bộ quy tắc & Template tài liệu Business Analysis

> **Phiên bản:** 3.12 | **Ngày:** 15/12/2026
> **Kiến trúc:** Layered OS (Core + Templates + Overlays)
> **Áp dụng:** Mọi loại dự án

---

## 🎯 Mục đích

Bộ **BA-document-rule** cung cấp:
- **Quy tắc chung** cho mọi tài liệu BA (chuẩn viết, quality check, models)
- **Template** cho từng loại tài liệu (Vision & Scope, BRD, SRS, Story Map...)
- **Overlay** tùy chỉnh theo loại dự án (In-house, Outsource, Product, Startup)
- **Project Classification Gate** để chọn đúng lớp tài liệu trước khi draft, đặc biệt không bỏ qua Product Vision cho product/platform/SaaS/app/B2B.

---

## 📐 Models & Frameworks tích hợp

| Model | Mục đích | File tham chiếu |
|-------|---------|----------------|
| **BACCM** | 6 khái niệm lõi BA (Change, Need, Solution, Stakeholder, Value, Context) | `core/principles.md` |
| **BABOK® v3** | 7 Knowledge Areas chuẩn quốc tế | `core/principles.md` |
| **MoSCoW** | Phân loại ưu tiên (Must/Should/Could/Won't) | `core/principles.md` |
| **Kano Model** | Phân tích mức hài lòng (Basic/Performance/Excitement) | `core/principles.md` |
| **INVEST** | Tiêu chí viết User Story | `core/principles.md` |
| **Given-When-Then** | Viết Acceptance Criteria chuẩn BDD | `core/principles.md` |
| **SWOT** | Phân tích chiến lược | `templates/brd.md` |
| **Impact Mapping** | Goal → Actors → Impacts → Features | `templates/vision-scope.md` |
| **5W1H** | Khung thu thập yêu cầu | `core/principles.md` |
| **RACI** | Ma trận phân công trách nhiệm | `references/raci-matrix.md` |
| **Lean Canvas** | 1-page business model (Startup) | `overlays/startup-mvp/` |

---

## 📁 Cấu trúc thư mục

```
BA-document-rule/
│
├── README.md                          ← Bạn đang đọc file này
├── QUICK-START.md                     ← 5 phút bắt đầu dự án mới
│
├── core/                              ← CORE LAYER — Quy tắc bất biến
│   ├── 00-ba-process-framework.md     Quy trình BA 5 pha + BABOK mapping
│   ├── principles.md                  BACCM, MoSCoW, Kano, INVEST, GWT, SWOT, 5W1H
│   ├── writing-guide.md              Chuẩn viết, format, versioning, SMART req
│   ├── diagram-guide.md              Trỏ về BA-agent/so_do.md (chuẩn vẽ sơ đồ)
│   ├── quality-checklist.md          DoR, DoD, BACCM check, review checklist
│   ├── glossary.md                   Thuật ngữ BA
│   ├── evaluation-protocol.md        C-S-K-A Matrix 3.3: inline audit + Multi-LLM phases
│   ├── impact-analysis-guide.md      Phân tích ảnh hưởng: Scoring + Ripple Effect + Regression Map
│   ├── persona-simulation.md         Review vai trò trên từng tài liệu; số vai trò bắt buộc theo Tier (Tier 3 đủ 21)
│   ├── document-rulebook.md          Ma trận độc giả và quy chuẩn từng loại tài liệu
│   ├── intake-triage.md              Phân loại yêu cầu thành lối L0–L4
│   ├── evidence-source-gate.md       Sổ nguồn, gate bằng chứng, kế hoạch elicitation
│   ├── product-reconstruction-guide.md Khảo sát REA và đặc tả tái dựng sản phẩm có sẵn
│   ├── slice-baselining.md           Chốt theo lát cắt dọc
│   ├── human-accountability.md       Việc người phải làm (H1–H6), Hard Gate 8
│   ├── pilot-protocol.md             Chạy thử trên dự án thật
│   ├── stakeholder-conflict-resolution.md ⭐ Conflict protocol + decision ownership matrix (v3.4)
│   ├── code-traceability-audit.md    Đối soát Requirement vs Code
│   ├── predictive-ba-guide.md        Risk Management: pattern-based detection
│   ├── customer-intelligence-guide.md Khai thác & phân tích thông tin KH
│   ├── project-classification-gate.md ⭐ Phân loại dự án + bắt buộc Product Vision cho product/B2B
│   ├── pre-flight-checklist.md       ⭐ Pre-Flight Engine: checklist per document type (v3.0)
│   ├── traceability-validator.md     ⭐ Auto-scan cross-doc: BRQ→FR→US→TC + NFR chain (v3.2)
│   ├── screen-inventory-guide.md     ⭐ Screen Inventory & Wireframe enforcement (v3.0)
│   ├── requirement-quality-rubric.md ⭐ 5-point rubric + 8 Smell Detector (v3.3)
│   ├── decision-analysis-framework.md ⭐ Weighted Scoring, Pugh, CBA, Decision Tree (v3.3)
│   ├── nfr-discovery-guide.md        ⭐ 7 câu hỏi + 5 kỹ thuật phát hiện NFR (v3.3)
│   ├── rigor-tiers.md                ⭐ 3 Tier rủi ro quyết định độ sâu tài liệu (v3.5.0)
│   ├── strategy-analysis-guide.md    ⭐ Vấn đề → phương án → Go/No-Go (v3.5.0)
│   ├── solution-evaluation-guide.md  ⭐ Benefit Register, review 30/60/90 (v3.5.0)
│   ├── senior-ba-rubric.md           ⭐ Thang năng lực BA + cross-check nghĩa (v3.5.0)
│   └── process-decomposition-guide.md ⭐ Phân rã quy trình L0→L3 (v3.3)
│
├── knowledge-index/                    ← Index cục bộ — chỉ manifest được commit
│   ├── manifest.json                   Thống kê build index
│   └── chunks.jsonl                    (local-only, gitignore) chunk trích từ sách bên thứ ba, search bằng `scripts/knowledge_index_search.py`
│
├── templates/                         ← TEMPLATES — Mẫu tài liệu phụ
│   ├── vision-scope.md               + Impact Mapping, Context Diagram
│   ├── brd.md                        + SWOT, 5W1H, MoSCoW, Kano
│   ├── stakeholder-map.md            + Power/Interest Grid, RACI
│   ├── process-flow.md               + As-Is/To-Be, Gap Analysis, BPMN 2.0 (pool/lane)
│   ├── srs.md                        + NFR categories, State/Sequence Diagram
│   ├── user-story-map.md             + INVEST, GWT, MoSCoW, Kano, Release Plan
│   ├── data-model.md                 + ERD, Data Dictionary, Index Strategy
│   ├── uat-plan.md                   + Entry/Exit Criteria, Traceability
│   ├── change-log.md                 + CR workflow, Impact Analysis
│   ├── meeting-minutes.md            + Decision Log, Risk Escalation, Open Items (v3.2)
│   ├── handover-checklist.md         + Knowledge Transfer, Warranty
│   ├── api-specification.md          + REST conventions, Auth flow
│   ├── as-is-process.md              ⭐ As-Is: Current State + Pain Points + Gap Analysis (v3.0)
│   ├── risk-register.md              ⭐ Risk Register + Response Strategies + Heatmap (v3.2)
│   ├── data-migration-plan.md        ⭐ Migration: Source→Target + Rollback (v3.0)
│   ├── screen-inventory.md           ⭐ Screen list + Navigation Map + Responsive (v3.0)
│   ├── product-reconstruction-dossier.md ⭐ Hồ sơ khảo sát, độ phủ và gap log
│   ├── post-implementation-review.md ⭐ PIR: Benefits + Lessons + Tech Debt (v3.2)
│   ├── ai-feature-spec.md            ⭐ AI Behavior + Confidence Matrix + Fallbacks (v3.1)
│   ├── business-case.md              ⭐ Investment case, ROI, options, Go/No-Go
│   ├── raid-log.md                   ⭐ Risks, Assumptions, Issues, Dependencies
│   ├── rbac-matrix.md                ⭐ Role, permission, data scope, SoD controls
│   ├── reporting-specification.md    ⭐ KPI, dashboard, report, data source mapping
│   ├── operational-readiness-checklist.md ⭐ Go-live, support, training, rollback
│   ├── test-strategy.md              ⭐ SIT/UAT/regression/NFR coverage strategy
│   ├── user-research-plan.md         ⭐ Research objective, script, synthesis plan
│   ├── product-analytics-spec.md     ⭐ Funnel, event taxonomy, experiment metrics
│   ├── bpmn-modeling-standard.md     ⭐ BPMN 2.0 (pool/lane) notation and review rules
│   └── data-governance-plan.md       ⭐ Ownership, classification, quality, retention
│
├── overlays/                          ← OVERLAYS — Tùy chỉnh theo loại dự án (7 loại)
│   ├── inhouse/overlay-config.md      In-house: SRS Lite, flexible
│   ├── outsource/overlay-config.md    Outsource: formal, sign-off, NDA, payment
│   ├── product/overlay-config.md      Product: BRD, OKR, A/B test
│   ├── startup-mvp/overlay-config.md  Startup: Lean Canvas, 2-4 docs only
│   ├── government/overlay-config.md   ⭐ Chính phủ: đấu thầu, nghiệm thu, ATTT, LGSP (v3.3)
│   ├── healthcare/overlay-config.md   ⭐ Y tế: PHI, HL7/FHIR, clinical validation (v3.3)
│   └── fintech/overlay-config.md      ⭐ Fintech: PCI-DSS, AML/KYC, reconciliation (v3.3)
│
├── templates/industry/                 ← INDUSTRY TEMPLATES — Chỉ dùng cho Gov/HC/FT (9 files, v3.3.1)
│   ├── regulatory-compliance-matrix.md 🏛️🏥💰 Feature → Regulation mapping + Gap Analysis
│   ├── procurement-bidding-spec.md     🏛️ HSMT, ước lượng ngân sách, đào tạo CBCC
│   ├── multi-level-acceptance.md       🏛️🏥 Nghiệm thu nhiều cấp + Clinical Validation
│   ├── clinical-workflow-map.md        🏥 Clinical Pathway + DDI Rules + Data Flow
│   ├── data-privacy-consent.md         🏥💰 PHI/PII classification + Consent Management
│   ├── industry-integration-spec.md    🏛️🏥💰 LGSP/HL7 FHIR/Open Banking integration
│   ├── transaction-recon-spec.md       💰 Transaction lifecycle + Double-entry + Reconciliation
│   ├── aml-kyc-process.md              💰 eKYC Tiering + AML Rules + SAR
│   └── security-continuity-plan.md     🏛️🏥💰 STRIDE Threat Model + DR/BCP + ATTT
│
└── references/                        ← REFERENCES — Tài liệu tham khảo (9 files)
    ├── elicitation-techniques.md      Kỹ thuật thu thập yêu cầu
    ├── estimation-guide.md            Ước lượng: T-Shirt, Planning Poker, 3-Point
    ├── raci-matrix.md                 Hướng dẫn RACI
    ├── tools-recommendation.md        Công cụ khuyến nghị
    ├── anti-patterns.md               ⭐ 15 sai lầm BA + Root Cause + Self-check (v3.2)
    ├── writing-examples.md            ⭐ Mẫu viết: Precondition/Exception/BR/NFR/TC (v3.3)
    ├── communication-packaging.md     ⭐ 4 package types: CEO/Dev/QC/End-User (v3.3)
    ├── ba-knowledge-base.md           Knowledge base BA đã chắt lọc, dùng độc lập không cần folder nguồn
    └── ba-knowledge-cards.json        Retrieval cards cho search offline theo chủ đề BA
```

---

## 🚀 Bắt đầu nhanh

1. Đọc **`QUICK-START.md`** — hướng dẫn 5 phút
2. Chạy **`core/project-classification-gate.md`** để phân loại dự án và add-ons
3. Chọn **overlay** phù hợp → biết cần tạo tài liệu nào
4. Nếu là product/platform/SaaS/app/B2B/commercializable MVP, tạo **Product Vision Document** trước Project Charter/BRD
5. Với BRD/SRS/User Story/AC, tham chiếu `../Curated templates/` trước để lấy format/ví dụ thực chiến, rồi copy **templates** markdown cần thiết → điền thông tin dự án
6. Dùng **`core/quality-checklist.md`** để review trước sign-off
7. Nếu stakeholder mâu thuẫn nhau, chạy **`core/stakeholder-conflict-resolution.md`** trước khi khóa wording trong BRD/SRS/UAT

---

## 📖 Đọc theo vai trò

| Vai trò | Bắt đầu từ đâu |
|---------|----------------|
| **BA mới** | `core/principles.md` → `core/writing-guide.md` → `QUICK-START.md` |
| **BA có kinh nghiệm** | `QUICK-START.md` → Chọn overlay → Copy templates |
| **PM** | `core/00-ba-process-framework.md` → `references/raci-matrix.md` → `templates/raid-log.md` |
| **Sponsor / PO** | `templates/business-case.md` → `templates/product-analytics-spec.md` |
| **Dev Lead** | `templates/srs.md` → `templates/data-model.md` → `templates/api-specification.md` → `templates/rbac-matrix.md` |
| **QC Lead** | `templates/test-strategy.md` → `templates/uat-plan.md` |
| **Ops / Support** | `templates/operational-readiness-checklist.md` → `templates/handover-checklist.md` |
| **Trainer** | `core/principles.md` (BACCM, models) → `core/quality-checklist.md` (DoR/DoD) |
| **BA knowledge curator** | `references/ba-knowledge-base.md` |
| **Review tài liệu theo vai trò** | `core/persona-simulation.md` — vai trò bắt buộc theo Tier trên từng tài liệu (Tier 3 đủ 21); PASS/ISSUE/N/A có căn cứ, phát hiện có bằng chứng và người cần xác nhận |
| **Cập nhật chuẩn BA đến 21/11/2026** | `../knowledge-source/ba-update-2026-11-21.md` và bản nền `ba-update-2026-11-14.md` (nguồn và cách áp dụng) |
| **Agent/runtime retrieval** | `references/ba-knowledge-cards.json` qua `scripts/knowledge_search.py` |
