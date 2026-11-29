# 스킬의 strict 일관성 검사 결과 해석

`CONSISTENCY.json`을 원본 결과 그대로 보관한다. strict 검사 결과는 FAIL이며 PASS로 바꾸지 않았다. 현재 남은 오류는 `validation_report_stale_parameter_value`로, 도구의 이름 기반 휴리스틱이 `review_preview.mesh.part_face_counts.reaction_spine = 4328`이라는 **삼각 면 개수**를 `spine_length_mm = 650`이라는 **길이**로 대응시켜 발생한다. 이 두 값은 서로 다른 물리량이다. 실제 길이는 source/model.py와 parameters.yaml, feature_registry의 X20..670 및 기하 시험으로650mm를 확인했다. 이 도구 오류를 피하려고 원본 보고서의 면 개수를 삭제하거나 부품 이름을 바꾸지 않았다.

부가 warning도 brief 문장에650이 없다는 이름 휴리스틱에서 발생한다. 실제 설계 사양은 spec/current.yaml에 기록한다. 초기의 누락된 mesh parameter snapshot·source path·provenance는 실제로 보완했고, 해당 오류는 재검사에서 사라졌다.

별도의 50개 모델/물리/guard 시험과 저장 파일 재개방·해시 대조는 그 범위에서 통과했다. strict 도구 결과와 물리 시험의 의미는 구분하며, 현재 패키지의 제조 승인·ISO 적합성 판정은 모두 보류다.
