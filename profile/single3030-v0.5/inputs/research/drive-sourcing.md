# 단일 700 mm 3030 인장시험기 구동계 소싱

> 최신 ISO 정규 시편 범위 논의에 따른 10 kN 구동 검토는 [drive-10kn-feasibility.md](drive-10kn-feasibility.md)에 있다. 아래 PG27 구성은 **2 kN 부분 범위용 보존안**이며, 10 kN 설계에 전용하지 않는다. 짧은 신규 레일 조사도 [rail-sourcing.md](rail-sourcing.md)로 분리했다.

조회일: **2026-11-29**. 작업 범위는 리드스크루·너트·축지지·모터·커플링이며, 기존 프린터·보드 접속, 설정 변경, 구매, 업체 연락을 수행하지 않았다. 보유 3030은 0원, 직접 CNC 가공할 부품과 출력비는 구매합계에서 제외한다. 최신 요청에 따라 QIDI Q2 X 레일은 사용하지 않고 짧은 새 레일을 별도 소싱 중이다. 기존 엔더3/이전안과 구분되는 독립 조사이다.

**우선안은 PG27 + SFU1605 + 제조사가 확인된 BK12/BF12이다.** 모터 토크와 축지지의 공개 수치는 2 kN 목표에 맞지만, 실제 구매할 볼스크류의 제조사 정격, 판매 옵션 재고, 국내 배송 포함 결제액이 아직 확정되지 않았다. 따라서 “2 kN 지속 운전이 검증된 완성 구동계” 또는 “80만원 미만 구매 확정”이라고 표현할 수 없다.

## 1. 추천 구성은 두 개로 제한

| 구성 | 조합 | 2 kN 계산토크 | 20% 추가 저항 여유 포함 | 고정/지지측 | 고정측 정적 허용 축력 |
|---|---|---:|---:|---|---:|
| A-preferred | PG27 + SFU1605 | 1.768 N·m | 2.122 N·m | THK BK12+BF12 | 3.25 kN |
| B-conditional-compact | PG27 + SFU1204 | 1.415 N·m | 1.698 N·m | THK BK10+BF10 | 3.1 kN |

- **A를 우선**한다. 16 mm 축은 12 mm보다 굽힘·가공·조립 측면에서 유리하나, 실제 하중 구간의 축경·길이와 좌굴은 최종 CAD에서 별도로 계산한다.
- B는 너트 외형 축소가 꼭 필요할 때 검토하는 조건부 대안이다. SFU1204의 최종 제조사, 정격, 양단 가공도와 재고를 별도로 확보해야 한다.
- THK BK12의 동정격 축하중은 6.66 kN, 정적 허용 축력은 3.25 kN이다. BK10은 각각 6.08/3.10 kN이다. 동정격하중은 허용 연속하중과 동일한 뜻이 아니며, 이 표의 허용값은 실제 THK 제품에만 적용한다. [THK support unit official catalog](https://tech.thk.com/en/products/pdf/en_a15_319.pdf)
- 대체품은 **SYK BK12**로 특정할 수 있다. 제조사 공개값은 동정격 7.10 kN, 축방향 하중한도 3.04 kN이다. SR TECH도 BK12의 동정격 725 kgf, 한계 310 kgf를 공개하지만 국내 견적은 미확정이다. 이름만 같은 무명 BK12로 이 수치를 옮기면 안 된다. [SYK BK12](https://www.syk-tw.com/en/product/201701110002/4/1185), [SR TECH BK support units](https://srfa.kr/product/support-unit-bk/)

시험 최대 사용하중은 2 kN으로 유지한다. 로드셀에 30% 이상의 용량 여유를 주는 요청이 시험기의 허용하중을 2.6 kN으로 올리는 것은 아니다. 참고로 THK BK12 허용값/2 kN은 1.625이며, 2.6 kN보다도 크다. 이는 고정측 축지지의 공개 허용값 비교일 뿐 전체 기계의 안전율이 아니다.

## 2. 계산과 운전 속도

가정: 볼스크류 효율 η = 0.90. 제조사 확정값이 아닌 토크 선별용 가정이다. 하중 F = 2,000 N, 리드 p는 m/rev, 속도 v는 mm/min이다.

`T = F × p / (2π × η)`  
`n_screw = v / lead_mm`  
`n_motor = n_screw × 26.85`

A에서 T = 1.768 N·m이며, 씰·예압·조립 저항 등의 20% 여유를 별도로 넣으면 2.122 N·m이다. 2.6 kN 자체에 필요한 계산토크는 2.299 N·m이다. 이 계산에는 미정인 실제 예압·마찰, 급가속, 충격과 정렬 오차가 포함되지 않는다.

A의 속도:

| 이동속도 mm/min | 스크루 rpm | 모터 본체 rpm |
|---:|---:|---:|
| 1 | 0.20 | 5.37 |
| 5 | 1.00 | 26.85 |
| 10 | 2.00 | 53.70 |
| 20 | 4.00 | 107.40 |
| 50 | 10.00 | 268.50 |

PG27의 공식 곡선은 **24 V, 1.68 A, half-step** 조건이며 출력축 속도 약 3~28 rpm 구간을 제시한다. 곡선이 3 N·m를 넘더라도 감속기의 **최대 허용 3 N·m**를 상한으로 사용한다. 순간 허용 5 N·m는 지속 시험 토크로 쓰지 않는다. 1~10 mm/min에 해당하는 출력축 0.2~2 rpm은 공개 곡선의 측정 구간 아래이므로, 실제 TMC2209 구동에서 그 구간의 안정성과 토크를 실측해야 한다. [PG27 official pull-out torque curve](https://www.omc-stepperonline.com/download/17HS19-1684S-PG27_Torque_Curve.pdf)

현재 제조사 상품 사양은 실제 감속비 26.85:1, 감속기 효율 80%, 1.68 A/phase, 위상저항 1.8 Ω, 출력축 Ø8×20 mm, 무부하 백래시 ≤3°를 제시한다. 감속기 전 holding torque 0.52 N·m를 운전 정격으로 사용하지 않았다. 공개 자료의 “maximum permissible torque”는 감속기 한도이며, 이 시험기의 연속 수명·열평형 측정 결과가 아니다. [Same motor official specification page](https://www.omc-stepperonline.com/de/nema-17-schrittmotor-bipolar-l-48mm-w-uebersetzungsverhaeltnis-27-1-planetengetriebe-17hs19-1684s-pg27)

## 3. SKR Mini E3/TMC2209 전류와 발열

실제 보드 버전과 냉각 상태는 아직 모른다. 확인 가능한 V3 공식 자료는 12/24 V 입력과 내장 TMC2209를 제시한다. 다른 버전과 핀맵을 섞지 말고, 버전 확인 후 해당 공식 도면과 Klipper 예제를 적용한다. [BTT SKR Mini E3 V3 manual](https://raw.githubusercontent.com/bigtreetech/BIGTREETECH-SKR-mini-E3/master/hardware/BTT%20SKR%20MINI%20E3%20V3.0/Hardware/BTT%20SKR%20MINI%20E3%20V3.0%20user%20manual.pdf)

Klipper의 `run_current`는 **A RMS**이다. 모터의 1.68 A 표기를 그대로 `run_current: 1.68`로 복사하지 않는다. 구형 제조사 도면에는 1.68 A DC/phase로 적혀 있어, 전류 정의가 확인될 때까지 1.68/√2 ≈ 1.188 A RMS를 보수적 상한으로 취급할 수 있다. 초기 시운전 제안은 **1.0 A RMS**, 검증 전 임시 상한은 **1.18 A RMS**이다. 이는 보드의 연속 정격을 인증하는 설정값이 아니다. [Klipper config reference](https://www.klipper3d.org/Config_Reference.html#tmc2209), [STEPPERONLINE Rev A PG27 drawing, manufacturer document hosted as product attachment](https://m.media-amazon.com/images/I/A1pRS5UMyWL.pdf)

현재 위상저항 1.8 Ω를 사용한 단순 동손 추정 `Pcu ≈ 2 × I_RMS² × R`은 1.0 A RMS에서 3.60 W, 1.18 A RMS에서 5.01 W이다. 드라이버 손실과 철손은 별도이며, 모터·드라이버 온도와 경고를 실제 냉각 조건에서 관찰해야 한다. Klipper 공식 문서는 전류를 올릴수록 모터와 드라이버의 발열이 증가한다고 설명하며, 일반적으로 spreadCycle이 토크와 위치 정확도에 유리하다고 한다. [Klipper TMC driver tuning](https://www.klipper3d.org/TMC_Drivers.html)

부하가 걸린 상태에서 `hold_current`를 임의로 낮추거나 모터를 끄는 동작은 별도의 하중 유지/제어된 해제 설계와 함께 정한다. 이 문서는 장치 설정을 변경하지 않았다.

## 4. 구매 경로와 가격의 확정 정도

| 부품 | 수량 | 표시가/경로 | 배송·옵션·재고 | 현재 판정 |
|---|---:|---|---|---|
| 17HS19-1684S-PG27 | 1 | 제조사 직구 **US$30.17** | 중국 재고 표시. 한국 배송료·최종 결제액 미확인 | 규격 후보 확정, 최종가 미확정 |
| SFU1605 + 너트 | 1 | MIZO **기본 50,000원** | 길이 옵션 추가금 미확인, 배송 3,300원. 품절 문구 노출 | 예산 참고값, 2 kN 정격과 재고 미확인 |
| THK BK12 + BF12 | 각 1 | 제조사 정격/도면 확실, 국내 정확한 형번 견적 미확정 | 재고·배송·최종가 미확인 | 등급이 확인된 제품으로 조달 필요 |
| 성일 SDWA-31C 8×10 | 1 | MTBmall **기본 24,000원** | 배송 3,500원, 축경 가공 옵션/재고 미확인, 품절 문구 노출 | 4 N·m 본체 정격, 정확한 보어/슬립토크 확인 필요 |

위 표의 가격 근거: [STEPPERONLINE 17HS19-1684S-PG27 product](https://www.omc-stepperonline.com/nema-17-stepper-motor-bipolar-l-48mm-w-gear-ratio-27-1-planetary-gearbox-17hs19-1684s-pg27), [MIZO domestic SFU1605 screw with nut](https://mizo.kr/product/sfu1605-%EB%B3%BC%EC%8A%A4%ED%81%AC%EB%A5%98-2001000mm-c7%EA%B8%89-%EC%99%B8%EA%B2%BD16-%EB%A6%AC%EB%93%9C5/109/), [MTBmall SDWA31C](https://mtbmall.co.kr/product/sdwa-31c-%EC%84%B1%EC%9D%BC%EA%B8%B0%EA%B3%B5-%EC%BB%A4%ED%94%8C%EB%A7%81/3726/). 판매 페이지가 존재하고 기본가가 보인다는 사실만으로 현재 주문 가능하다고 보지 않았다.

저렴한 국내 BK12의 기본가는 50,000원+배송 3,000원이나 제조사가 THK/SYK/SR TECH로 특정되지 않으므로 정격품 대신 넣어 합계하지 않았다. [Bearingstore domestic BK12](https://bearingstore.co.kr/product/%EA%B5%AD%EC%82%B0-%EC%84%9C%ED%8F%AC%ED%8A%B8-%EC%9C%A0%EB%8B%88%ED%8A%B8-%EB%B3%BC%EC%8A%A4%ED%81%AC%EB%A5%98-bk-%ED%83%80%EC%9E%85-bk12/4725/)

볼스크류는 공급사별 정격이 다르다. 예를 들어 Mecheltron의 **1001-605-xxxx SFU1605** 제품 자료는 Ca 7.6 kN, C0a 17.5 kN를 제시한다. 같은 표의 **20.1 kN는 SFU2010 값**이므로 1605에 옮기면 안 된다. 이 자료의 정격을 제조사 불명의 국내 SFU1605에 적용할 수 없다. 해당 정확한 제품의 한국 배송 및 최종가는 확인되지 않았다. [Mecheltron ball screw product datasheet dated2025-02-05](https://www.mecheltron.info/uploads/doku/Kugelumlaufspindeln/Datasheet_Ball_Spindles_en.pdf)

구매예산 배분 제안은 구동계 전체 **30만원 이내 목표**이다. 모터·스크루/너트·정격 고정/지지측·커플링·배송을 모두 포함하는 내부 배분 한도이며 판매 견적이 아니다. 정격품 축지지 견적이 열려 있으므로 총 기계 60만원 권장/80만원 미만 달성 여부는 현재 확정할 수 없다. 해외 가격은 환율을 가정해 원화 확정액으로 바꾸지 않았다. CNC 가공판·모터브래킷·너트하우징과 출력비는 사용자 직접 제작으로 구매 합계에서 제외한다.

## 5. CAD에 넘길 치수

제조사 **현재 도면 승인 후 가공**을 전제로 한다. 감속기 전면은 일반 NEMA17의 31×31 mm 장착홀과 다르다.

| 부품 | 외형/축 | 체결 기준 | 근거와 제한 |
|---|---|---|---|
| PG27 구형 제조사 실도면 | 본체 최대42.3 정사각, 모터48+감속기35=83, 기어박스Ø36, 출력축Ø8×20, D-cut15, 파일롯Ø22×2 | **4-M3, PCDØ28, 상하좌우**. 중심 기준(±14,0),(0,±14). 나사 깊이는 미기재 | 구형 Rev A 도면을 다운로드/시각 확인. 현재 제품의 전기 사양은 달라 현행 도면 대조 필요 |
| THK BK12 | 폭60×높이43, 축중심 높이25, 축방향 본체25/너트포함29, 베어링축Ø12 | 바닥4-Ø6.6, **46×13** 패턴. Ø10.8 카운터보어 깊이1.5 | THK PDF 14~15페이지 실도면 시각 확인 |
| THK BF12 | 폭60×높이43×길이20, 축중심25, 축Ø10 | 바닥2-Ø6.6, 간격46. 카운터보어 동일 | THK PDF 22~23페이지 실도면 시각 확인 |
| SFU1605 참고 외형 | 너트몸체Ø28, 플랜지Ø48, 두께10, PCD38, 홀Ø5.5, 예시 L50 | 고정저널Ø12/M12×1, 커플링끝 예시Ø10, 지지끝Ø10 | 실제 판매품 너트 L42/44/50 및 홀 각도/가공부가 다를 수 있다. **미확정 제조사 공용 가공도 아님** |
| SDWA-31C | Ø31.8×L33.5, 각 축 삽입깊이11.6 | 목표 보어8×10 | 본체 허용4 N·m. 보어별 슬립과 가공 옵션은 별도 확인 |

도면 경로:

- [구형 PG27 제조사 도면 원본 미러](PG27-manufacturer-legacy-drawing-mirror.pdf), [시각 확인 PNG](PG27-manufacturer-legacy-drawing-mirror.png). 공식 현재 파일: [PG27 current linked full datasheet](https://files.omc-stepperonline.com/17HS19-1684S-PG27_Full_Datasheet.pdf).
- [THK 전체 공식 PDF](THK-support-units-en_a15_319.pdf). [BK12 전면](THK-BK12-14.png), [BK12 측면](THK-BK12-15.png), [BF12 전면](THK-BF12-22.png), [BF12 측면](THK-BF12-23.png).
- 커플링 제조사 자료: [SUNG-IL SDW-C coupling official](https://www.sungilfa.co.kr/en/products/coupling/sd/sdwc/). 정확한 Ø8/Ø10 보어의 슬립 정격이 필요하면 NBK MJC-30CS-RD-8-10은 제조사가 정격12.5/슬립9.3 N·m를 공개하는 대체 후보이나 가격은 이번 범위에서 미확정이다. [NBK MJC30CSRD8-10 official](https://www.nbk1560.com/en/products/coupling/couplicon/jaw_type/MJC-CS-RD/MJC-30CS-RD/MJC-30CS-RD-8-10/?SelectedLanguage=en)

하중 경로는 **너트→스크루→고정측 앵귤러 베어링→CNC 금속 지지판→구조물**로 만든다. 모터 축 허용 축력은 50 N이므로 2 kN를 모터나 커플링에 맡기면 안 된다. BF측은 축방향 자유 이동을 허용하고, 실제 시험 하중에서 스크루 유효 구간이 인장이 되도록 배치하는 편이 유리하다. 압축되는 구간이 있으면 실제 나사골 지름과 지지 길이로 좌굴을 검토한다.

## 6. 제외한 구동계

- **PG5 + SFU1605:** 계산토크1.768 N·m에 추가 저항 여유20%를 주면2.122 N·m이다. PG5 공식 상품 페이지는 허용3 N·m, 공식 토크곡선 PDF는2 N·m로 서로 다르다. 보수적2 N·m 상한을 적용하면 여유가 부족하며 실제 SKR 전류에서 확인된 운전토크도 없어 2 kN 지속용 우선안에서 제외한다. [STEPPERONLINE PG5 official product](https://www.omc-stepperonline.com/nema-17-stepper-motor-bipolar-l-48mm-w-gear-ratio-5-1-planetary-gearbox-17hs19-1684s-pg5), [PG5 official torque curve](https://www.omc-stepperonline.com/download/17HS19-1684S-PG5_Torque_Curve.pdf)
- **PG5 + SFU1204:** 이론상1.415 N·m/여유포함1.698 N·m이지만 PG27보다 토크 여유가 적고 실제 구매 너트 정격도 미확정이므로 두 추천안에는 넣지 않는다.
- **TR12 리드2:** 효율을0.25~0.40으로만 가정해도2 kN에서약1.59~2.55 N·m가 필요하다. 시동마찰·예압·나사/너트 재료·PV 한도와2 kN 축력 정격이 확인되지 않은 범용 T12 너트는 선택하지 않는다. 기존 프로젝트의 T12 리드 표기가 서로 달랐던 문제도 그대로 이어받지 않는다.

## 7. 완료/미확정 경계

완료: 2 kN 토크·속도 계산, 3 N·m 감속기 상한 적용, 정격을 공개한 축지지 후보, 국내 기본 가격 근거, 원도면/치수 확인, 전류 단위와 발열 계산.

미확정: 최종 볼스크류 제조사·길이·너트/양단 승인도·Ca/C0a, 정격품 축지지의 국내 견적, 옵션 재고와 한국 배송 포함 결제액, 실제 보드 버전·전류 정의·냉각, 조립 후2 kN 지속 부하 실측. 이 항목이 열려 있어 전체 구성의 정격과 예산을 보장하지 않는다.

기계 가이드·3030·그립·로드셀·금속 부품 강도와 실제 검증은 전체 설계에서 별도 처리한다. 이 조사는 물리 시험이나 완성기 인증을 수행한 결과가 아니다.

