# ISO 신율계 필수 미견적 항목: 제한 소싱

조사일 2026-11-29. 검색어 6개를 한도로 제조사 ISO 9513 class 1/0.5 명시, 75 mm 우선/50 mm 대안, 최대 strain 20~50%를 검토했다. 구매·견적 문의·외부 연락·하드웨어 접속은 하지 않았다. 칼리퍼, 일반 카메라, DIY LVDT/encoder를 등급 검증 없이 대체품으로 승인하지 않았다.

**결론: 공식 등급을 확인한 후보는 Epsilon 3542 한 제품군의 두 구성이다. 가격 공개가 없어 모두 `null`, 필수 미견적으로 BOM에 남겨야 한다. 중국 YYU-75/10 등은 이번 제한 검색에서 제조사 원문 등급·정확한 range·국내 조달을 확인하지 못했으므로 저가 확정안으로 올리지 않았다.** 80만 원 예산에 맞추기 위해 신율계나 신호 조절·교정 비용을 누락할 수 없다. 현재 완성 시스템의 ISO 9513 적합성은 미검증이다.

## 확인된 제품 구성

| 항목 | 우선 후보 | 대안 후보 |
|---|---|---|
| 제조사/계열 | Epsilon Technology 3542 | 동일 계열 |
| 구체 구성 후보 | **3542-075M-050-ST** | **3542-050M-050-ST** |
| 표점거리 | 75 mm | 50 mm |
| 인장 측정 범위 | +50% = **+37.5 mm** | +50% = **+25 mm** |
| 목표 20~50% 대응 | nominal range상 대응 | nominal range상 대응 |
| 적용 방향 | 풀사이즈 A1 75 mm 게이지 우선 | A2 50 mm 또는 A1의 허용 50 mm 조건이 확정된 경우 |
| 제조사 등급 문구 | 모든 standard configuration ISO 9513 **class 0.5**, test certificate 포함 | 동일 |
| 공개 구매가/KRW | `null` | `null` |
| 운송·부가세·납기·재고 | 미확인 | 미확인 |

제조사 ordering table은 75/50 mm, +50%(-050), ST 조합을 제공하며 ST는 -40~100 °C이다. 75/80 mm 구성의 압축 범위는 각주에 -6 mm로 별도 명시되므로 일반 -10%를 그대로 대입하지 않았다. 실제 주문 code와 해당 구성의 최종 certificate/range는 조달 시 확인해야 한다. 제품군의 표준 구성 선언은 현재 기계의 교정 완료를 뜻하지 않는다. [E1]

## 장착·가동 공간

3542는 시편 표면의 knife edge 두 점을 quick-attach wireform/스프링/밴드로 잡는 접촉식이다. 평판용 표준 attachment의 명시 범위는 최대 두께 12 mm·폭 31 mm이며, 표준 ISO 플라스틱 명목 10×4 mm 단면을 범위상 포함한다. 그러나 75 mm 표점은 A1 평행부 명목 80 mm 내의 양 끝에 가깝다. 실제 어깨/그립과 몸체 간섭, 정렬, 미끄럼, 표면 손상은 실물로 확인해야 한다. [E1]

제조사는 대부분의 조건에서 파단까지 부착 가능하다고 설명하되, **파단 시 폭발적으로 분해되는 UD 복합재/유사 재료, 비강성 그립, 측정범위 초과** 등에서는 미리 제거하거나 비접촉계를 쓰도록 명시한다. 엔지니어링 CF 시편을 무조건 파단까지 장착 가능하다고 승인하지 않는다. 제거가 필요하면 제거 후 strain 데이터의 유효 범위와 대체 측정 절차도 별도 결정해야 한다. [E1]

37.5/25 mm는 **신율계 표점 간 변화량**이다. 이를 레일 최소 스트로크나 그립 이동량과 같다고 쓰지 않는다. 신율계 본체·암·wireform의 구성별 외형과 무게는 현재 shortlist에서 미확정이며 mount CAD 입력으로 임의 생성하지 않는다. 50%보다 큰 연신 재료는 -100 구성 또는 다른 기종을 다시 검토해야 한다.

## 한국 조달과 공개 가격

Epsilon 본사 South Korea 페이지는 **ISG Co., Ltd.**를 primary authorized representative로 명시한다. 국내 조달 경로가 존재한다는 1차 근거이며 실제 재고·납기·가격이 확인된 것은 아니다. 이번에는 연락하지 않았다. [E2]

국내 공식판매점이라고 표시하는 게이지월드도 3542 제품과 한국어 자료를 공개하지만, 가격은 공개하지 않는다. 업체 자칭과 제조사 본사의 대표 지정은 구분한다. 최종 조달 경로는 본사의 현재 지정 경로를 우선 확인한다. [E2][E3]

## forceport/Pi 연동과 추가 비용

3542는 350 Ω full bridge, 권장 여기 5~10 V, 공칭 출력 2~4 mV/V인 strain-gauge 장치이다. GPIO/USB 숫자 센서가 아니며 전자부가 필요하다. 여기 5 V라면 full-scale nominal 출력은 약 10~20 mV이므로 ADC의 gain·reference·입력 공통모드·offset 여유를 계산해야 한다. CAS 힘계와 동일 단일 채널을 공유하거나 서로 다른 여기 출력을 묶지 않는다. [E1]

연동 후보는 두 가지다.

1. **Epsilon DSCUSB**: 제조사가 strain-gauged extensometer를 PC에 직접 연결하는 USB interface로 제공한다. virtual COM의 ASCII 명령, mm/inch 또는 mV/V 출력 보정, 1~200 sample/s를 명시한다. Pi/Linux driver와 forceport의 수집 adapter, force stream과의 시간 동기화는 이번에 검증하지 않았다. 공개가는 `null`이다. [E4]
2. **별도 bridge ADC/conditioner**: ADS1220 등 신율 전용 독립 채널을 설계해 mm/strain으로 보정하고 forceport가 힘·신율을 공통 시간축으로 기록한다. 이는 설계 후보다. ADC bit 수·클럭 공유만으로 시스템 class 1이 성립하지 않으며 회로·소프트웨어·교정·동기 지연 모두 미완료다. Klipper `load_cell`의 g 단위 출력을 신율 mm라고 재표시하지 않는다.

forceport 구현 관점에서 필수 상태는 `extensometer_present`, 실제 gauge/range, calibration ID, 유효 raw/extension/strain, timestamp/지연, saturation·단선·영점 상태이다. 연결이 없거나 calibration이 유효하지 않으면 ISO 시험 준비 완료로 표시하지 않는다. E 추가 정확도는 해당 strain 구간과 장치 전체에서 별도 검증한다.

## YYU-75/10과 DIY 후보 처리

중국 YYU 명칭은 여러 공급사/카탈로그에 나타났으나 이번 6개 검색어 한도에서 **정확히 YYU-75/10의 제조사 원문 ISO 9513 class 1/0.5, 75 mm gauge/실제 측정 range, 가격 및 국내 조달**을 함께 확인하지 못했다. 이 제품을 규격 적합·구매 확정 후보로 승인하지 않는다. 모델명을 해석해 75 mm gauge/10 mm range라고 가정할 수도 없다. 만약 그 사양이 나중에 확인되더라도 `10/75 = 13.33%`여서 요구 최대 20~50%에는 부족한 range이다. 이 문장의 수치는 조건부 산술이며 검증된 YYU 제품 사양이 아니다.

다이얼게이지·디지털 칼리퍼·DIY LVDT·일반 카메라/영상 encoder는 개발 후보로 남길 수 있다. ISO 9513 class 검증, 필요한 E용 정확도, 장착 및 전체 측정 chain 교정 전에는 합격 처리하거나 신율계 예산을 0원으로 치환하지 않는다.

## BOM에 반드시 남길 항목

| BOM ID | 필수 항목 | 수량 | 금액 KRW | 상태 |
|---|---|---:|---:|---|
| EXT-01 | 접촉 신율계 75 mm/+50% 우선 또는 규격 profile에 맞는 50 mm/+50% | 1 | `null` | 제조사 class 0.5 후보 확인, 가격 미공개·미견적 |
| EXT-02 | 전용 conditioner/bridge ADC 및 커넥터·케이블/forceport 연동 | 1식 | `null` | DSCUSB 또는 별도 ADC 경로 미선정 |
| EXT-03 | 실제 사용 구성·범위의 신율계/전자부 교정·검증 | 1식 | `null` | 미완료, 제조사 certificate 범위 확인 필요 |
| EXT-04 | 장착 부품·보호/파단·케이블 간섭 대응 | 1식 | `null` | 실물 및 mount 치수 미확정 |

현재 합계는 확정 총액이 아니라 **필수 미견적 금액이 남은 부분합**이다. 제품 등급·국내 판매 경로가 확인됐다는 것과 예산 내 구매·연동·교정·ISO 시험 가능이 확인됐다는 것은 다른 단계다.

공식 자료:

- E1 [Epsilon 제조사 3542 사양·ordering table](https://www.epsilontech.com/products/axial-extensometer-model-3542/)
- E2 [Epsilon 제조사의 한국 공식 대표 안내](https://www.epsilontech.com/south-korea/)
- E3 [게이지월드 국내 3542 판매·기술 안내](https://gageworld.co.kr/solution/epsilon/extensometer-3542/)
- E4 [Epsilon 제조사 DSCUSB interface](https://www.epsilontech.com/products/usb-interface-for-extensometers-model-dscusb/)

검색 한계: 영어/중국어 YYU·ISO 9513 및 Epsilon/한국 대표 관련 총 6개 검색어 후 추가 검색을 중단했다. 공식 제조사 원문으로 등급을 확인한 후보만 위 shortlist에 포함했다. 공개 가격은 발견하지 못했고 외부 연락을 하지 않았으므로 모든 미견적 비용을 null로 보존했다.
