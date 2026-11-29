CODE = '3209'
PROJECT = '家庭清洁产品标签条款检索'
ROLE = '零售商品合规审核员'
UI = False
MODULES = {'pack_market': {'label': '包装上市工单',
                 'purpose': '读取销售日、地区、语言和精确包装容积',
                 'core': 'parser.py'},
 'notice_timeline': {'label': '公告版次时态',
                     'purpose': '识别销售日版本，阻断将来公告和重叠版次',
                     'core': 'effective.py'},
 'clause_postings': {'label': '标签条款倒排',
                     'purpose': '用双路倒排证据融合文本与受控主题',
                     'core': 'indexing.py'},
 'label_exemptions': {'label': '标签适用与例外',
                      'purpose': '核对类别、语言、渠道和容量例外',
                      'core': 'applicability.py'},
 'citation_offsets': {'label': '原文区间索引',
                      'purpose': '为归一化短语保留原文字符区间',
                      'core': 'source_map.py'},
 'compliance_digest': {'label': '标签条款核验单',
                       'purpose': '复核偏移、保留排除理由和人工标签诊断',
                       'core': 'review.py'}}
