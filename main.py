import torch
from torch.utils.data import Dataset as TorchDataset
from transformers import AutoModelForCausalLM, AutoTokenizer, TrainingArguments, Trainer
from peft import LoraConfig, get_peft_model, TaskType
import json
import os
import multiprocessing

# 1. 커스텀 PyTorch 데이터셋 정의 (에러 많은 datasets 라이브러리 우회)
class JoseonDataset(TorchDataset):
    def __init__(self, data, tokenizer, max_length=64):
        self.data = data
        self.tokenizer = tokenizer
        self.max_length = max_length

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        item = self.data[idx]
        combined_text = f"질문: {item['instruction']} 답변: {item['output']}"
        
        tokenized = self.tokenizer(
            combined_text,
            padding="max_length",
            truncation=True,
            max_length=self.max_length,
            return_tensors="pt"
        )
        
        # Squeeze to remove batch dimension from tokenizer output
        return {
            "input_ids": tokenized["input_ids"].squeeze(0),
            "attention_mask": tokenized["attention_mask"].squeeze(0),
            "labels": tokenized["input_ids"].squeeze(0) # Causal LM은 입력을 라벨로 사용
        }

def main():
    # Windows 멀티프로세싱 지원을 위해 추가
    multiprocessing.freeze_support()

    # 1. 사용할 초경량 모델 지정
    model_id = "Qwen/Qwen2.5-0.5B"

    print("모델과 토크나이저를 로드합니다. (CPU 환경이므로 시간이 조금 걸릴 수 있습니다.)")
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    tokenizer.pad_token = tokenizer.eos_token 

    # CPU 전용으로 모델 로드
    model = AutoModelForCausalLM.from_pretrained(
        model_id, 
        device_map="cpu", 
        torch_dtype=torch.float32 
    )

    # 2. LoRA 설정 (LORA Config)
    lora_config = LoraConfig(
        task_type=TaskType.CAUSAL_LM,
        inference_mode=False,
        r=8,
        lora_alpha=16,
        lora_dropout=0.05,
        target_modules=["q_proj", "v_proj"]
    )

    # 원본 모델에 LoRA 어댑터 장착
    model = get_peft_model(model, lora_config)

    # 학습 가능한 파라미터 수 확인
    model.print_trainable_parameters()

    # 3. 데이터셋 로드 (joseon_dataset_200.json 사용)
    json_path = 'joseon_dataset_200.json'
    if not os.path.exists(json_path):
        print(f"에러: {json_path} 파일이 없습니다. LORA_train_set.py를 먼저 실행해 주세요.")
        return

    with open(json_path, 'r', encoding='utf-8') as f:
        raw_data = json.load(f)

    # 커스텀 데이터셋 객체 생성
    train_dataset = JoseonDataset(raw_data, tokenizer)

    # 4. 학습 설정 (Training Arguments)
    training_args = TrainingArguments(
        output_dir="./lora_test_results",
        learning_rate=2e-4,
        per_device_train_batch_size=1, 
        num_train_epochs=3,            # 더 깊은 학습을 위해 3 에포크로 증량
        use_cpu=True,                  
        logging_steps=5,               # 로그 간격 조정
        remove_unused_columns=False,
        dataloader_num_workers=0,       # Windows 환경 안정성을 위해 0으로 설정
        save_strategy="no",             # 실습용이므로 체크포인트 저장 생략
        report_to="none"                # 외부 로그 생략
    )

    # 5. Trainer 객체 생성 및 학습 시작
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
    )

    print("\nLoRA 학습을 시작합니다...")
    trainer.train()
    print("학습 완료!\n")

    # 5.5 모델 및 가중치 저장
    save_dir = "model"
    os.makedirs(save_dir, exist_ok=True)
    print(f"학습된 모델과 LoRA 가중치를 '{save_dir}' 디렉토리에 저장합니다...")
    model.save_pretrained(save_dir)
    tokenizer.save_pretrained(save_dir)
    print("저장 완료!")

    # 6. 학습된 모델로 간단한 추론(Inference) 테스트
    print("추론 테스트를 진행합니다...")
    model.eval()
    test_text = "질문: 삼남 지방의 가뭄 대책을 보고하라."
    inputs = tokenizer(test_text, return_tensors="pt").to("cpu")

    with torch.no_grad():
        outputs = model.generate(
            **inputs, 
            max_new_tokens=30, 
            pad_token_id=tokenizer.eos_token_id
        )

    print("\n[생성 결과]")
    print(tokenizer.decode(outputs[0], skip_special_tokens=True))

if __name__ == "__main__":
    main()