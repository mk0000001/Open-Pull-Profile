# 단일3030 ISO 인장시험기 v0.5 검토판

보유3030×700mm 한 개를 베이스로 사용하는 수평 인장시험기 설계입니다. Q2 레일 재사용은 철회하고 신규 HIWIN220mm 레일과 MGN12H 블록 두 개, 유효 이동80mm를 선택했습니다. 별도2020은 쓰지 않습니다. **현재는 제작 승인 전 검토판이며,10kN 정격·실물 조립 완성·ISO 적합성을 입증한 제품이 아닙니다.**

- [FreeCAD 저장 파일](outputs/Single3030_v0.5.0_ISO_review.FCStd)
- [전체 STEP](outputs/step/single3030-iso-tensile-tester.step), [개별 부품 STEP](outputs/step/parts)
- [실제 형상으로 만든 미리보기](review/assembly-review.png), [검토 화면](review/index.html)
- [ISO 요구사항과 적용 범위](ISO_REQUIREMENTS.ko.md)
- [구매 부품표와 견적 상태](BOM_PURCHASE.ko.md), [기계 판독 BOM](BOM_PURCHASE.json)
- [제작 보류 사유 및 DFM](validation/RELEASE_GATES.md), [독립 검토](validation/INDEPENDENT_REVIEW.md)
- [반력판 수치해석](validation/BEAM_FEM.json), [그립3D 해석](validation/fea/grip_study/REPORT.md)

ISO527-1:2019와527-2:2025를 시험 방법의 목표로 기록했습니다. CF 재료의 적용 파트와 FFF 시편 제작 조건은 현재 규격 원문으로 확정해야 합니다. 황색170×20×4mm 시편과75mm 표점은 배치 참고이며 어깨 반경·공차가 확정된 규격 시편 제작 도면이 아닙니다. 표준 시편의 전체 길이가 레일 길이와 같아야 하는 것은 아닙니다. 두 블록의 발자국과 끝단 여유를 제외한 스트로크를 기준으로220mm를 골랐습니다.80mm 이동량은 임의의 고연신 소재 전체에 대한 보증이 아닙니다.

10kN은 계산용 설계 목표입니다.3030의 제조사·단면·연결부가 확인되지 않아 강도 기여를0으로 두고650×100×20mm 강재 반력판을 별도 배치했습니다. 반력판만의 무공 단면 이론 질량은 약10.2kg(밀도7850kg/m³ 가정)입니다.700mm 베이스와 달리 인라인 모터 배치 전체 외형은 약1010×270×262mm입니다. 소형·경량 설계로 최적화된 상태는 아닙니다.

기하 형상56개를 실제로 저장하고 재개방했습니다. FreeCAD 문서는 이름 붙은 개별 PartDesign Feature와 치수·상태 스프레드시트로 구성됩니다. **가져온 형상의 완전한 FreeCAD 파라메트릭 피처 이력을 제공하는 것은 아닙니다.** 재현 가능한 설계 원본은[구조화 사양](spec/current.yaml),[변수](parameters.yaml),[모델 소스](source/model.py)입니다. 상용 부품은 공개 도면에서 재구성한 외형이며 미확인 내부 치수는 가공 원본으로 쓰면 안 됩니다.

검증 재현(프로젝트 루트에서 실행):

```powershell
python -m pip install -r requirements-model.txt
python -m unittest discover -s tests
python tools/build_review.py
```

STEP는 설치된 engineering-3d-modeling 스킬의 `scripts/export_step.py`에 이 프로젝트 경로를 전달해 내보냅니다. 이 경로가 전체·개별 STEP와 해시가 있는 매니페스트를 함께 생성합니다. FreeCAD에서 `tools/OpenReview.FCMacro`를 실행하면 이 STEP들을 읽어 이름 붙은 부품·상태표가 있는 FCStd를 저장합니다. 파일이 저장되어 있다는 사실은 부품의 체결·강도·시험 정확도를 입증하지 않습니다.

출력 부품6개는 AgentsCAD DFAM 규칙 검사에서 모두 actionable overhang0이므로 modifier/verifier를 실행하지 않았습니다. 현 배치의 다리·리미트 마운트·전자함을 검토한 결과이며, 실제 PCB/스위치 장착과 베이스 체결부는 미완성입니다. 출력물이 주 인장 하중을 전달하지 않도록 구성했습니다.

구매 목표는 권장60만원·최대80만원 미만입니다. 보유3030, 자가 CNC 부품과 출력 비용은 제외했습니다. 필수 미견적 항목과 ISO 계측·교정 항목이 남아 있어 총액은 UNKNOWN이며 예산 내 완성을 주장하지 않습니다. 가격 미확인 항목을0원으로 합산하지 않습니다.
