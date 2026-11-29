# 家庭清洁产品标签条款检索深度登记

- 领域：AI/ML - 搜索与推荐
- 规模：小型
- 使用者与场景：零售商品合规审核员查找适用包装语言与销售地区的条款和证据。

## 功能模块

| 模块 | 使用者动作 | 入口 | 核心文件 | 测试 |
|---|---|---|---|---|
| M1 包装上市工单 | 读取销售日、地区、语言和精确包装容积 | `GET /api/module/pack_market` | `src/manual_delta/pack_market/parser.py` `src/manual_delta/pack_market/service.py` `src/manual_delta/pack_market/contracts.py` | `tests/test_pack_market.py` |
| M2 公告版次时态 | 识别销售日版本，阻断将来公告和重叠版次 | `GET /api/module/notice_timeline` | `src/manual_delta/notice_timeline/effective.py` `src/manual_delta/notice_timeline/service.py` `src/manual_delta/notice_timeline/contracts.py` | `tests/test_notice_timeline.py` |
| M3 标签条款倒排 | 用双路倒排证据融合文本与受控主题 | `GET /api/module/clause_postings` | `src/manual_delta/clause_postings/indexing.py` `src/manual_delta/clause_postings/service.py` `src/manual_delta/clause_postings/contracts.py` | `tests/test_clause_postings.py` |
| M4 标签适用与例外 | 核对类别、语言、渠道和容量例外 | `GET /api/module/label_exemptions` | `src/manual_delta/label_exemptions/applicability.py` `src/manual_delta/label_exemptions/service.py` `src/manual_delta/label_exemptions/contracts.py` | `tests/test_label_exemptions.py` |
| M5 原文区间索引 | 为归一化短语保留原文字符区间 | `GET /api/module/citation_offsets` | `src/manual_delta/citation_offsets/source_map.py` `src/manual_delta/citation_offsets/service.py` `src/manual_delta/citation_offsets/contracts.py` | `tests/test_citation_offsets.py` |
| M6 标签条款核验单 | 复核偏移、保留排除理由和人工标签诊断 | `GET /api/module/compliance_digest` | `src/manual_delta/compliance_digest/review.py` `src/manual_delta/compliance_digest/service.py` `src/manual_delta/compliance_digest/contracts.py` | `tests/test_compliance_digest.py` |

## 陷阱登记

| TRAP | 现象 | 朴素实现会怎样 | 本项目处理 | 处理位置 | 测试 |
|---|---|---|---|---|---|
| TRAP-42 | 将来发布的公告提前进入索引 | 把之后才公开的销售要求纳入历史审单 | 先获知时点后做有效日过滤 | `src/manual_delta/notice_timeline/effective.py` | `tests/test_notice_timeline.py::test_later_notice_does_not_change_historical_applicability` |
| TRAP-25 | 同编号条款存在重叠公告 | 随文件导入顺序任意决定版次 | 冲突版次一并隔离并给出证据 | `src/manual_delta/notice_timeline/effective.py` | `tests/test_notice_timeline.py::test_overlapping_revisions_are_withheld_as_a_pair` |
| TRAP-50 | 标签路和文本路量纲不同 | 主词频路吞掉受控主题召回 | 倒数排名融合忽略分数尺度 | `src/manual_delta/clause_postings/indexing.py` | `tests/test_clause_postings.py::test_rank_fusion_is_unchanged_when_signal_units_scale` |
| TRAP-45 | 全角字符和组合标记造成原文索引错位 | 用归一化偏移切原文时截断原字 | 为每个归一化字符保存原始片段并校验原文回读 | `src/manual_delta/citation_offsets/source_map.py` | `tests/test_citation_offsets.py::test_offsets_round_trip_original_unicode_with_expansion` |
