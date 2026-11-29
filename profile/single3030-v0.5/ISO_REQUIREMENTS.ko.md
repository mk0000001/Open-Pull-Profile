# ISO 측정 요구사항 — Single3030 v0.5

확인일 2026-11-29. 사용자 요구는 **ISO 규격에 따른 측정**이다. 현재 설계는 **10 kN 작업 범위 후보·23 °C·신품 220 mm 레일·80 mm 이동**이며, 완성기의 10 kN 정격과 ISO 적합성은 아직 검증되지 않았다. 외부 ISO 인증 또는 ISO/IEC 17025 인정 취득은 사용자 요구에 추가하지 않는다. 구매 범위와 미견적 항목은 [BOM_PURCHASE.ko.md](BOM_PURCHASE.ko.md)에 있다.

## 규격과 검증 항목

| 요구 | 적용 및 근거 | 현재 상태 / 완료 조건 |
|---|---|---|
| 일반 인장시험 | **ISO 527-1:2019**가 현행 발행판이며 개정 예정 상태다. 후속 AWI를 현행판으로 사용하지 않는다. [ISO 공식 상태](https://committee.iso.org/standard/527-1?browse=ics) | 선택 metric·절차·보고조항 전체 대조 미완료 |
| 경질/반경질 플라스틱 | **ISO 527-2:2025**, 2025-06-18 발행. short fibre 충전 컴파운드도 범위에 포함한다. [국가표준기관 EVS 범위](https://www.evs.ee/en/iso-527-2-2025) | 2012판 명칭/치수만으로 현행 적합 판정 금지 |
| CF 적용 파트 | **ISO 527-4:2023**에도 short/milled fibre가 포함되고 사출 시편에는 -2를 참조하는 주석이 있다. “CF는 전부 -4”, “단섬유는 항상 -2”로 고정하지 않는다. [ISO 공식 범위](https://www.iso.org/standard/85809.html) | 실제 섬유 연속성·배향·제작법·시험 목적별 파트 확정 필요 |
| 시편 형상·제작 | **ISO 20753:2023**. A1은 사출, A2는 sheet/shaped article에서 기계가공한 시편의 명칭이다. [ISO 원문 공개 미리보기 §6.1](https://cdn.standards.iteh.ai/samples/83642/3f31c860b40e4957b873a9fabbf2153d/ISO-20753-2023.pdf) | 직접 FFF 출력형을 사출 A1과 동일 제조 이력으로 표시하지 않음. 현행 최종 치수·공차표와 FFF 적용 경로 미확정 |
| 힘 측정계 | 공개 527-1 §5.1.4는 **ISO 7500-1 class 1**을 요구한다. 24 bit ADC·셀 정격만으로 충족하지 않는다. [527-1 원문 공개 미리보기](https://ecommerce.sist.si/catalog/standards/sist/5f6896fc-3ba6-4a7a-a29d-9493ff6daf2f/sist-en-iso-527-1-2019), [ISO 7500-1:2018 범위·2026 확인](https://www.iso.org/standard/72572.html) | 실제 사용하는 저하중~최고하중 범위에서 조립 측정계의 오차·반복·영점·분해능 등을 검증. 정적 교정을 파단 동적 성능으로 확대하지 않음 |
| 신율 측정계 | 공개 527-1 §4.1은 load와 elongation 측정, §5.1.5.1은 접촉식 **ISO 9513 class 1** 또는 동등 비접촉 정확도를 설명한다. [527-1 공개 원문](https://ecommerce.sist.si/catalog/standards/sist/5f6896fc-3ba6-4a7a-a29d-9493ff6daf2f/sist-en-iso-527-1-2019), [ISO 9513:2012 및 정오표](https://www.iso.org/standard/41619.html) | 기본 신율계/전자부/교정이 필수 미해결 항목. 강도만 보고한다는 이유의 전체 면제는 확인되지 않음 |
| 속도·기록 | 선택한 속도를 규정 공차로 유지하고 force/extension을 충분한 속도로 동기 기록한다. 제조사 설명은 A1/A2의 E에 1 mm/min, 이후 재료에 따라 5/50 mm/min을 안내한다. [ZwickRoell 설명](https://www.zwickroell.com/industries/plastics/thermoplastics-and-thermosetting-molding-materials/tensile-test-iso-527-1-2/) | 강도시험의 최종 속도는 해당 재료/파트 절차로 확정. 50 mm/min 보편 강제값 또는 ADC SPS만으로 적합 판정 금지 |
| 상태조절·반복·실측 | 공개 527-1은 재료 규격 우선, 부재 시 ISO 291 조건/최소 16 h(합의 예외), 선호 23±2 °C·50±10%RH(수분 비민감성 예외), 방향별 최소 5개, grip 파단/slip 교체를 설명한다. [공개 원문 §7–9.3](https://ecommerce.sist.si/catalog/standards/sist/5f6896fc-3ba6-4a7a-a29d-9493ff6daf2f/sist-en-iso-527-1-2019) | PA6의 건조·흡습·어닐링을 별도 기록. CAD 단면 대신 실제 폭/두께를 적절한 접촉 방법으로 측정 |
| AM 기록 | **ISO/ASTM 52924:2023**, **52927:2024**, **ISO 17295:2023**을 AM 특성·시편 제작·좌표 표현의 보완 경로로 검토한다. [52924](https://www.iso.org/standard/76909.html), [52927](https://www.iso.org/standard/81802.html?browse=tc), [17295](https://www.iso.org/standard/76471.html?browse=tc) | 표준 전문 확인과 함께 시험축/적층축/래스터, 출력 위치·설정·lot·수분/후처리·파단 위치·제외 사유를 기록. FFF 시험 적합성 자동 승인 아님 |

## 시편 크기와 80 mm 이동의 관계

| 예비 배치용 명목값 | A1 계열 | A2 계열 |
|---|---:|---:|
| 전장 | ≥170 mm | ≥150 mm |
| 평행 목 길이 / 목 폭 / 선호 두께 | 80 / 10 / 4 mm | 60 / 10 / 4 mm |
| 초기 그립 간격 L | 약 115 mm | 약 115 mm |
| 표점거리 L0 | 75 mm 선호; QC/별도 지정 시 50 mm | 50 mm 제조사 안내 |

A1의 75/50 mm 조건은 현행 527-2 §5.2 공개 원문으로 확인했다. 나머지는 기계 공간 검토용 제조사 명목 자료이며 **현행 최종 표의 어깨·반지름·공차를 완전히 대조한 제작 원도는 아니다.** [527-2:2025 공개 원문](https://ecommerce.sist.si/catalog/standards/iso/9d55cbc8-5096-4e1e-bb26-ce74eea5c4d9/iso-527-2-2025), [제조사 기술 안내](https://www.zwickroell.com/industries/plastics/thermoplastics-and-thermosetting-molding-materials/tensile-test-iso-527-1-2/)

전장 170 mm는 장착되는 시편 길이, 그립 간격 115 mm는 초기 두 그립 위치, 표점거리 75 mm는 신율계 두 측정점 사이 거리다. **80 mm는 시험 중 이동 가능한 크로스헤드 거리**로 서로 다른 값이다. 공개 ISO 장치 조항에서 특정 레일 길이 자체를 지정하는 근거는 없었다. 220 mm 레일에 45.4 mm 블록 두 개를 70 mm 중심 간격으로 배치하고 양끝 10 mm를 남기면 기하상 `220−(70+45.4)−20=84.6 mm`, 후보 이동 80 mm보다 4.6 mm 크다. 이는 실제 시편/그립/셀/하드스톱 간섭과 하중하 변형을 제외한 배치 계산이다. [HIWIN 작성 카탈로그](https://www.damencnc.com/userdata/file/3456-3_HIWIN_MGN_and_MGW_Product_Catalog_2023.pdf)

필요 이동량에는 시험의 그립 변위뿐 아니라 장착 조절·seating·장치 compliance·정지 여유가 들어간다. L=115 mm에서 nominal strain을 ΔL/L로 정의한 경우 10%는 11.5 mm, 50%는 57.5 mm라는 계산 예다. **표점 strain 50%를 같은 그립 변위로 간주하지 않는다.** 신율계 범위와 레일 stroke를 각각 검증한다.

A22/A25 축소형은 존재하지만 이번 공개 범위에서 현행 최종 치수표·공차·속도·FFF 제조 허용 조건 전체를 확보하지 못했다. 하중이나 레일을 줄이기 위해 임의 축소한 시편을 ISO 형상으로 승인하지 않는다. [ISO 20753 원문 공개 부분](https://cdn.standards.iteh.ai/samples/83642/3f31c860b40e4957b873a9fabbf2153d/ISO-20753-2023.pdf)

## 하중과 신율의 보고 범위

힘은 `F(N)=예상 인장강도(MPa)×실측 초기 단면(mm²)`로 선별한다. 40 mm²에서 2 kN은 50 MPa에 불과하다. 고정 제조사 TDS 입력의 PPS-CF 87 MPa, PA6-CF 102 MPa, PPA-CF 168 MPa는 각각 **3.48/4.08/6.72 kN**이다. 이 입력은 **2026-10-25 확인 버전**이며 현재 상품 revision 동일성·이번 시편의 실제 강도는 재확인하지 않았다. 서로 다른 출력/수분/열 이력을 재료 순위로 해석하지 않는다. [PPS-CF V1.0](https://store.bblcdn.eu/s8/default/623b28bf2fbe495fa9dd559a85f494ed/Bambu_PPS-CF_Technical_Data_Sheet.pdf), [PA6-CF V3.0](https://store.bblcdn.com/b2abc59ac250492b979a52f1ce3e61b3.pdf), [PPA-CF V1.0](https://store.bblcdn.eu/s8/default/f592e57fe69c40289897513bdd2b61bc/Bambus_PPA-CF_Technical_Data_Sheet_2ab26420-79f5-4692-888e-090006814050.pdf)

10 kN는 **면적≤40 mm²·예상강도≤250 MPa·명시한 grade/방향/수분 상태**의 설계 범위 후보다. ISO가 모든 시험기에 10 kN을 요구하는 것은 아니다. 사용자 지정 셀 30% 여유는 `10×1.3=13 kN`이며 SBA 1 tf=9.80665 kN은 부족, **SBA 2 tf=19.6133 kN**가 용량 후보이다. 이 셀 정격은 기계의 구조 정격·과부하 설정값·힘 class 1과 다르다. [CAS SBA 카탈로그](https://www.caskorea.co.kr/data/item/1615273098/SBACATALOG.pdf)

강도 σm 계산은 첫 국부 최대 force와 초기 단면을 이용한다. E용 ±1 μm 신율이 강도 산식에 직접 필요한 것은 아니지만, 전체 ISO 시험 절차의 기본 elongation/장치 요구 면제는 확인되지 않았다. **신율계를 생략한 ISO PASS를 부여하지 않는다.** [527-1 공개 정의·장치 조항](https://ecommerce.sist.si/catalog/standards/sist/5f6896fc-3ba6-4a7a-a29d-9493ff6daf2f/sist-en-iso-527-1-2019)

E/표점 strain을 보고하려면 규정 strain을 독립 측정한다. E의 0.05~0.25% 구간에서 L0=50 mm는 구간 폭 100 μm/요구 ±1 μm, L0=75 mm는 150 μm/±1.5 μm이다. 모터 encoder는 모터 위치이고 일반 카메라/칼리퍼/DIY LVDT는 class 1 검증을 대체하지 않는다. 제조사가 class 0.5를 명시한 **Epsilon 3542-075M-050-ST**(+50%=37.5 mm)와 50 mm 구성(+25 mm)은 미견적 대안이며 전자부·교정·장착/파단 조건이 별도로 남는다. [Epsilon 공식 사양](https://www.epsilontech.com/products/axial-extensometer-model-3542/)

## ISO 표시 전 남은 확인

현행 최종 시편/절차/보고조항 대조, 직접 FFF 제조 경로, 장착 계측계의 유효 force/strain 범위와 교정, 하중별 실제 속도/동기 DAQ, 상태조절·치수 측정·반복/파단 보고, 전체 구조·그립 slip·안전 정지 실측이 남아 있다. CAD 치수 검사·계산·호스트 simulation이 통과해도 이 항목이 자동 완료되지는 않는다.

상세 근거와 접근 한계: [ISO 조사](../../../artifacts/single3030-redesign-20261129/research/iso-required-update.md), [신율계 소싱](../../../artifacts/single3030-redesign-20261129/research/extensometer-sourcing.md), [제어 검토](../../../artifacts/single3030-redesign-20261129/research/control-review.md). **유료 규격 구매, 외부 업체 연락, 실기 교정·성능 검증은 수행하지 않았다.**
