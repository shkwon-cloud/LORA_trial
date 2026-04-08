import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel
import os

def test():
    # 학습에 사용했던 베이스 모델 ID
    base_model_id = "Qwen/Qwen2.5-0.5B"
    # LoRA 가중치가 저장된 경로
    adapter_path = "./model"

    if not os.path.exists(adapter_path):
        print(f"에러: {adapter_path} 디렉토리가 없습니다. 먼저 main.py를 실행하여 학습을 완료해 주세요.")
        return

    print(f"베이스 모델('{base_model_id}')과 LoRA 가중치를 불러오는 중입니다...")
    tokenizer = AutoTokenizer.from_pretrained(adapter_path)
    base_model = AutoModelForCausalLM.from_pretrained(
        base_model_id,
        device_map="cpu",
        torch_dtype=torch.float32
    )
    
    # 베이스 모델 위에 학습된 LoRA 가중치(Adapter)를 얹습니다.
    model = PeftModel.from_pretrained(base_model, adapter_path)
    model.eval()
    print("준비 완료! 조선시대 관찰사 '순현'에게 질문해 보세요. (종료하려면 'exit' 입력)\n")

    while True:
        user_input = input("질문: ")
        if user_input.lower() in ['exit', 'quit', '종료']:
            print("프로그램을 종료합니다.")
            break

        if not user_input.strip():
            continue

        # 모델이 학습 시 경험한 데이터 포맷("질문: ... 답변: ...")을 유지합니다.
        prompt = f"질문: {user_input} 답변:"
        inputs = tokenizer(prompt, return_tensors="pt").to("cpu")

        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=60,
                pad_token_id=tokenizer.eos_token_id,
                no_repeat_ngram_size=3,  # 문장 반복 방지
                do_sample=True,          # 약간의 창의성 허용
                top_p=0.9,
                temperature=0.7
            )

        full_output = tokenizer.decode(outputs[0], skip_special_tokens=True)
        # 생성된 텍스트 중 답변 부분만 깔끔하게 보여줍니다.
        if "답변:" in full_output:
            response = full_output.split("답변:")[-1].strip()
        else:
            response = full_output
        
        print(f"\n[순현 관찰사]: {response}")
        print("-" * 50 + "\n")

if __name__ == "__main__":
    test()
