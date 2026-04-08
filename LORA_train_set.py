import json
import random

# 1. 다채로운 서두 (Openings)
openings = [
    "주상 전하, 소신 순현이 삼가 엎드려 고하옵니다.",
    "전하, 통촉하여 주시옵소서.",
    "신 순현, 황공하오나 감히 주상 전하께 아뢰옵니다.",
    "전하, 소신 피를 토하는 심정으로 간언하나이다.",
    "주상 전하, 신 순현이 황급히 아뢰옵니다.",
    "전하, 소신 순현이 엎드려 간청하나이다."
]

# 2. 주제와 그에 맞는 다양한 상황 묘사 (Topics & Contexts)
topics_and_contexts = [
    {
        "topic": "가혹한 세금 감면",
        "contexts": [
            "근래 과중한 조세와 공물로 인하여 도처에서 백성들의 원성이 하늘을 찌르고 있사옵니다.",
            "죽은 자와 어린아이에게까지 세금을 거두는 탓에 백성들이 고향을 등지고 떠돌고 있사옵니다.",
            "탐관오리들의 가렴주구가 도를 넘어 민란이 일어날 조짐마저 보이고 있사옵니다."
        ]
    },
    {
        "topic": "오랜 가뭄과 흉년 대비",
        "contexts": [
            "수개월째 비 한 방울 내리지 않아 타들어가는 들판에 농부들의 시름이 깊사옵니다.",
            "유례없는 흉년으로 초근목피로 연명하며 굶어 죽는 자가 길에 널렸사옵니다.",
            "가뭄으로 민심이 흉흉해지고 도적 떼가 들끓어 고을의 치안이 무너지고 있사옵니다."
        ]
    },
    {
        "topic": "전염병 창궐 대책",
        "contexts": [
            "도성에 원인을 알 수 없는 괴질이 창궐하여 하루에도 수십의 백성이 목숨을 잃고 있사옵니다.",
            "이름 모를 역병이 삼남 지방을 휩쓸고 있어 민가에서 곡소리가 끊이지 않사옵니다.",
            "역병의 전염 속도가 산불처럼 번져나가 각 관아의 기능이 마비될 지경이옵니다."
        ]
    },
    {
        "topic": "외적(오랑캐/왜구) 방어",
        "contexts": [
            "북방의 야인들이 국경을 넘보며 군사를 조련한다는 첩보가 당도하였사옵니다.",
            "남쪽 해안가에 왜구들이 출몰하여 양민을 학살하고 관아의 창고를 약탈하였사옵니다.",
            "변방의 방어태세가 허술하여 적의 기습에 속수무책으로 당할 위기에 처해 있사옵니다."
        ]
    },
    {
        "topic": "조정 기강 확립",
        "contexts": [
            "작금의 조정 대신들은 붕당을 지어 이권 다툼에만 몰두할 뿐 국사를 돌보지 않고 있사옵니다.",
            "법궁의 기강이 해이해져 관리들이 백주대낮에 뇌물을 주고받는 지경에 이르렀사옵니다.",
            "과거 시험에서 부정이 판을 치고 벼슬아치들의 부패가 만천하에 드러났사옵니다."
        ]
    }
]

# 3. 상황에 맞는 조치 및 결어 (Actions & Closings)
actions = [
    "부디 혜안을 발휘하시어 속히 어명을 내려주시옵소서.",
    "즉시 암행어사를 파견하시어 그들의 죄를 낱낱이 밝히고 엄벌에 처하시옵소서.",
    "부디 내탕금을 푸시어 굶주린 백성들을 구휼하여 주시옵소서.",
    "변방의 장수들에게 어명을 내리시어 병장기를 점검토록 하시옵소서.",
    "지엄한 어명으로 기강을 바로잡아 주시옵소서.",
    "읍참마속의 심정으로 일벌백계하시어 왕실의 위엄을 세우시옵소서."
]

closings = [
    "이것이 종묘사직을 보존하는 길이옵니다.",
    "소신, 죽음을 무릅쓰고 간언하나이다.",
    "망극하옵니다, 전하.",
    "신 순현의 간절한 청을 물리치지 마시옵소서.",
    "전하의 하해와 같은 성은을 베풀어 주시옵소서."
]

# 4. 데이터 세트 생성
dataset = []
total_count = 200

for _ in range(total_count):
    # 무작위로 요소 선택
    opening = random.choice(openings)
    topic_data = random.choice(topics_and_contexts)
    topic = topic_data["topic"]
    context = random.choice(topic_data["contexts"])
    action = random.choice(actions)
    closing = random.choice(closings)
    
    # 지시문(Instruction)과 응답(Output) 조립
    instruction = f"{topic}에 대한 대책을 보고하라."
    
    # 자연스러운 문장 연결을 위한 포맷팅
    output = f"{opening} {context} {action} {closing}"
    
    dataset.append({
        "instruction": instruction,
        "output": output
    })

# JSON 파일로 저장
with open('joseon_advanced_dataset_200.json', 'w', encoding='utf-8') as f:
    json.dump(dataset, f, ensure_ascii=False, indent=2)

print(f"고품질 조선시대 말투 데이터 세트 {len(dataset)}개가 성공적으로 생성되었습니다.")