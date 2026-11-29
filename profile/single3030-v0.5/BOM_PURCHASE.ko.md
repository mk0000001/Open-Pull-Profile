# 구매 BOM — Single3030 v0.5

확인일 2026-11-29. **권장 구매예산 600,000원, 엄격 상한 800,000원 미만. 현재 총액은 UNKNOWN이며 예산 충족이 확인되지 않았다.** 10 kN은 설계 후보이고 완성기의 정격·ISO 적합성은 미검증이다. [구조화 BOM](BOM_PURCHASE.json), [ISO 요구사항](ISO_REQUIREMENTS.ko.md)

보유 3030 한 개와 직접 CNC 부품/그 재료·가공비, 출력물/출력비는 사용자 지정에 따라 구매합계에서 제외한다. 실제 제작비가 무료라는 뜻은 아니다. **Q2 레일은 사용하지 않고 신품 220 mm 레일과 블록 2개를 구매 대상으로 넣었다.** SKR/Pi는 보유 여부가 확정되지 않아 0원 처리하지 않았다.

## 확인된 부분합과 총액

| 구분 | 확인값 | 포함하지 않은 비용 |
|---|---:|---|

| 220L 레일+MGN12H 2개 상품 부분합 | **76,300원** | 최종 배송·VAT·재고 확인 |

| 모터+CL57T+MG5 해외 기본가 | **US$91.60** | 환율·한국 배송·세금·결제/수입 비용 |

| 나머지 필수 부품/계측·교정 34행 | **null / 미견적** | 전 항목이 닫힐 때까지 합계 미확정 |

| 완성 구매총액 | **UNKNOWN** | null을 0원으로 합산하지 않음 |

레일은 판매 HTML의 기본 22,300원+220L 옵션 5050 추가 5,200원=27,500원, 블록은 옵션 5043 추가 2,100원=24,400원×2=48,800원이다. 상품 영역의 배송 3,500원을 단순 더하면 79,800원이지만 일반 정책의 5,000원/LM가이드 착불 문구와 차이가 있어 최종 배송 포함가는 아니다. [국내 판매 옵션](https://www.wjbearingmall.com/goods/goods_view.php?goodsNo=1000001429)

## 전체 구매·미견적 목록

`null`은 필수 미견적이다. 표시 가격은 조사일의 기본가이며 옵션·재고·한국 도착가 확인과 다르다. 구동·계측 부품의 정격은 정확 모델에만 적용한다.

| ID | 부품·수량 | 표시 금액 | 확인 수준 / 구매 전 조건 |
|---|---|---:|---|

| D01 | [23HS45-4204D-E1000 폐루프 NEMA23 모터](https://www.omc-stepperonline.com/nema-23-closed-loop-stepper-motor-3-0nm-424oz-in-encoder-1000ppr-4000cpr-23hs45-4204d-e1000) × 1개 | US$36.02 | Ø8×21±1 mm. 중국 창고 예약 표시; 한국 배송·운전 토크·열 검증 미완료. |

| D02 | [CL57T-V41 외장 폐루프 드라이버](https://www.omc-stepperonline.com/closed-loop-stepper-driver-v4-1-0-8-0a-24-48vdc-for-nema-17-23-24-stepper-motor-cl57t-v41) × 1개 | US$36.39 | 24~48 V 외장 드라이버. SKR 3.3 V 신호를 직접 보장하지 않음. |

| D03 | [MG23-G5-D8 5:1 감속기](https://www.omc-stepperonline.com/mg-series-planetary-gearbox-gear-ratio-5-1-backlash-30arc-min-for-8mm-shaft-nema-23-stepper-motor-mg23-g5-d8) × 1개 | US$19.19 | 5:1/허용 25 N·m. 입력축 8~14 mm 조건; pilot·홀·키 승인도 필요. |

| D04 | [FON SFNU02505-4 스크루+너트, 승인 축단 가공](https://www.fonlinearguide.com/product/en/ballscrew.html) × 1세트 | null | 정확 FON 모델: Ca 16.91/C0a 48.09 kN. 길이·맞춤 축단·가공비 미견적. |

| D05 | [SYK WBK17-DF 중하중 고정측 지지](https://www.syk-tw.com/en/product/201701120005/4/1195) × 1세트 | null | 정확 중하중/NSK 사양 허용 축력 18.62 kN. 동봉품·국내 도착가 미확인. |

| D06 | [스크루 지지측 또는 캔틸레버 조건에 맞는 지지 구성](https://www.syk-tw.com/storage/%E9%81%B8%E8%B3%BC%E5%B0%8E%E5%BC%95/%E8%BB%B8%E7%AB%AF%E5%8A%A0%E5%B7%A5/WBK%E8%BB%B8%E7%AB%AF%E5%8A%A0%E5%B7%A5-1.jpg) × 1세트 | null | 현재 배치의 free-end 지지 필요성·방식부터 확정. 일반 BF20 임의 구매 금지. |

| D07 | [SUNG-IL SJCB-40C-GR 커플링, Ø14↔Ø15 후보](https://www.sungilfa.co.kr/en/products/coupling/sjc/sjcc/) × 1개 | null | 본체 정격 17 N·m. Ø14/15 보어·키·삽입·슬립 정격과 주문코드 미확정. |

| G01 | [신품 HIWIN MGN12-220L 레일](https://www.wjbearingmall.com/goods/goods_view.php?goodsNo=1000001429) × 1개 | 27,500원 | 옵션 5050: 22,300+5,200원. 220 mm 신품; 등급·재고·VAT·배송 미확인. |

| G02 | [HIWIN MGN12H 블록](https://www.wjbearingmall.com/goods/goods_view.php?goodsNo=1000001429) × 2개 | 48,800원 | 옵션 5043: 24,400원/개. 두 블록 합산 C0만으로 10 kN 승인 금지. |

| F01 | [CAS SBA 2tf 로드셀](https://www.caskorea.co.kr/data/item/1615273098/SBACATALOG.pdf) × 1개 | null | 2 tf=19.6133 kN. M18×1.5 유효 깊이·실제 등급·가격 미확정. |

| F02 | [정밀10V 브리지 여기원 및 여기 감시](https://www.caskorea.co.kr/data/item/1615273098/SBACATALOG.pdf) × 1식 | null | SBA 권장 10 V. 여기 안정도·감시·reference·보호 회로 필요. |

| F03 | [10V 브리지용 공통모드 변환·보호·필터 AFE](https://www.ti.com/product/INA818) × 1식 | null | 10 V 브리지의 약 5 V common-mode를 변환·보호하는 미선정 회로. |

| F04 | [힘 전용 bridge ADC/수집 채널](https://www.ti.com/lit/ds/symlink/ads1220.pdf) × 1식 | null | ADS1220 기능 후보. AFE·실효 정확도·단선 진단·guard 취득 경로 미완료. |

| C01 | [SKR Mini E3 제어보드](https://github.com/bigtreetech/BIGTREETECH-SKR-mini-E3) × 1개 | null | 보유 여부와 정확 보드 revision 미확정. 0원 처리하지 않음. |

| C02 | [Raspberry Pi 호스트](https://github.com/Klipper3d/klipper/blob/e6c3e65fd583f2759f60dbec20a559e45d08fbd3/klippy/extras/manual_stepper.py) × 1개 | null | 보유 여부/모델 미확정. Pi는 Klipper/forceport 호스트 후보. |

| C03 | microSD/저장·USB·호스트 연결 부품 × 1식 | null | 호스트 모델·동봉품 확인 후 저장장치/USB 구성을 확정. |

| C04 | [ESP 독립 force/heartbeat guard 보드](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/system/wdts.html) × 1식 | null | standalone 로컬 감시. ADC 소유권·firmware·reset 시 inhibit 미검증. |

| C05 | [SKR3.3V↔CL57T5V STEP/DIR/ENA line interface](https://www.omc-stepperonline.com/closed-loop-stepper-driver-v4-1-0-8-0a-24-48vdc-for-nema-17-23-24-stepper-motor-cl57t-v41) × 1식 | null | CL57T의 5/24 V 광절연 입력에 맞춘 전류·edge·고장 출력 검증 필요. |

| C06 | 모터/encoder/센서 차폐 배선·커넥터·터미널 × 1식 | null | encoder harness 동봉 여부, 차폐·접지·전선 정격·케이블 고정 미확정. |

| S01 | 양끝 NC 리미트 스위치 × 2개 | null | NC 양끝 감시 및 단선 진단. 모든 운전 mode에서 정지 실측 필요. |

| S02 | 래칭 비상정지 스위치 × 1개 | null | 수동 reset, 해제만으로 재가동 금지. 접점 수/정격 미선정. |

| S03 | DC 정격 차단 relay/contactor와 fail-deny 회로 × 1식 | null | 36 V DC 차단 전류·용착·잔류 에너지·guard 상실 동작 미검증. |

| S04 | [모터용36V DC 전원](https://www.omc-stepperonline.com/closed-loop-stepper-driver-v4-1-0-8-0a-24-48vdc-for-nema-17-23-24-stepper-motor-cl57t-v41) × 1개 | null | 모터/드라이버 부하·회생으로 전원 용량을 선정. 정확 제품 미선정. |

| S05 | [SKR24V 및 Pi/ESP5V 저전압 전원·변환](https://github.com/bigtreetech/BIGTREETECH-SKR-mini-E3) × 1식 | null | SKR 12/24 V, Pi/ESP 5 V 경로. SKR에 36 V 직접 공급 금지. |

| S06 | 주전원 차단·퓨즈·접지·전원단자 보호 × 1식 | null | 전류·선경·접지·퓨즈·방열/커버를 실제 회로에 맞춰 확정. |

| S07 | 하드스톱·파단 보호·케이블 보호 구매부품 × 1식 | null | 직접 CNC/FDM 부품 제외 후 남는 구매품. 정지 여유/파편 보호 검증 필요. |

| H01 | [M18×1.5 스터드·너트·와셔/회전방지](https://www.caskorea.co.kr/data/item/1615273098/SBACATALOG.pdf) × 1식 | null | M18×1.5 전용. 깊이·길이·등급·잠금·몸체 접촉 회피 검증. |

| H02 | [축정렬 joint/로드엔드 및 그립 연결 하드웨어](https://www.caskorea.co.kr/data/item/1615273098/SBACATALOG.pdf) × 1식 | null | 10 kN 하중·편심·나사산·유격에 맞는 연결구 정격 확인. |

| H03 | [레일/블록/지지/너트/3030 체결품](https://www.damencnc.com/userdata/file/3456-3_HIWIN_MGN_and_MGW_Product_Catalog_2023.pdf) × 1식 | null | M3 rail 9개/블록 8개 참고. 길이·강도·torque는 실물 두께/도면별 확정. |

| H04 | [잠금너트·슬리브·윤활/실링 소모품](https://www.syk-tw.com/en/product/201701120005/4/1195) × 1식 | null | 지지측 잠금/슬리브 동봉품 중복 제거. preload·윤활·실링 확정. |

| I01 | [접촉식 신율계 Epsilon3542-075M-050-ST 우선](https://www.epsilontech.com/products/axial-extensometer-model-3542/) × 1개 | null | 75 mm/+50%=37.5 mm, 제조사 class 0.5. 가격·장착·파단 예외 미해결. |

| I02 | [신율 전용 conditioner/DSCUSB 및 forceport연동](https://www.epsilontech.com/products/usb-interface-for-extensometers-model-dscusb/) × 1식 | null | DSCUSB ASCII/1~200 SPS 후보. Pi adapter·force/strain 시간 동기 미검증. |

| I03 | [힘 측정계 교정·검증 기준/서비스](https://www.iso.org/standard/72572.html) × 1식 | null | 실제 저하중~10 kN 측정계의 범위 검증. 외부 17025 인정 취득은 추가 의무 아님. |

| I04 | [신율계+전자부 실제사용범위 교정·검증](https://www.iso.org/standard/41619.html) × 1식 | null | 실제 표점·범위·전자부 포함. 기본 등급과 E 추가 정확도를 구분. |

| I05 | [시편 두께 측정 micrometer/접촉팁](https://ecommerce.sist.si/catalog/standards/sist/5f6896fc-3ba6-4a7a-a29d-9493ff6daf2f/sist-en-iso-527-1-2019) × 1식 | null | 두께 0.01 mm 단위 측정/적절한 팁·접촉력. 모델·교정 미선정. |

| I06 | [시편 폭 측정 caliper/기준](https://ecommerce.sist.si/catalog/standards/sist/5f6896fc-3ba6-4a7a-a29d-9493ff6daf2f/sist-en-iso-527-1-2019) × 1식 | null | 폭 0.1 mm 단위 측정. 신율계 대체품 아님. |

| I07 | [시험장 온도/RH 측정·기록](https://ecommerce.sist.si/catalog/standards/sist/5f6896fc-3ba6-4a7a-a29d-9493ff6daf2f/sist-en-iso-527-1-2019) × 1식 | null | 23±2 °C/재료별 RH 조건 기록. 기준·교정·위치 미선정. |

| I08 | [재료별 conditioning/보관 환경 확보](https://ecommerce.sist.si/catalog/standards/sist/5f6896fc-3ba6-4a7a-a29d-9493ff6daf2f/sist-en-iso-527-1-2019) × 1식 | null | 기존 시설 확인 전 0원 금지. PA 수분·건조/어닐링·conditioning 구분. |

| I09 | [실제 crosshead 변위·속도 검증 기준](https://ecommerce.sist.si/catalog/standards/sist/5f6896fc-3ba6-4a7a-a29d-9493ff6daf2f/sist-en-iso-527-1-2019) × 1식 | null | 실부하 변위/속도/슬립 검증용 독립 기준. 모터 encoder만으로 대체하지 않음. |


## 선택 이유와 실제 검증의 구분

**공학적 추천:** inline NEMA23+CL57T+MG23 5:1+FON02505+WBK17DF를 한 후보로 유지한다. 10 kN/리드 5/스크루 효율 0.90 가정의 토크는 8.842 N·m, 추가 저항 20% 포함 10.610 N·m, 기어 효율 90%에서 모터 요구는 2.358 N·m이다. 제조사 운전 곡선은 다른 드라이버/36 V 조건이며 1~30 rpm 미만 구간은 미측정이다. 전속도 10 kN 지속 운전이 입증된 구성은 아니다. [공식 구동 근거와 계산](../../../artifacts/single3030-redesign-20261129/research/drive-10kn-feasibility.md)

**셀 용량:** 10 kN×1.30=13 kN, SBA 2 tf의 19.6133 kN은 용량 선별 조건을 충족한다. 1 tf의 9.80665 kN은 10 kN 자체보다 작다. 셀 용량 여유 30%는 구조 안전율 또는 과부하 허용 상승값이 아니다. [CAS 원 카탈로그](https://www.caskorea.co.kr/data/item/1615273098/SBACATALOG.pdf)

**220 mm 레일/80 mm 이동:** 블록 길이 45.4 mm·중심 간격 70 mm·양끝 10 mm 조건의 기하상 84.6 mm만 확인했다. 시편 전장 170 mm, 초기 grip 115 mm, 표점 75 mm와 이동 80 mm는 서로 다른 값이다. 레일 C0를 두 배 더해 10 kN 합격으로 표시하지 않는다. [HIWIN 자료](https://www.damencnc.com/userdata/file/3456-3_HIWIN_MGN_and_MGW_Product_Catalog_2023.pdf), [ISO 배치 구분](ISO_REQUIREMENTS.ko.md)

**힘/안전 전자부:** 10 V 여기 브리지 signal의 약 5 V common-mode를 5 V HX711/ADS1220에 직결하지 않는다. 정밀 여기+common-mode 변환/보호+ADC의 실회로와 단선 진단이 필요하다. 로컬 guard는 force/센서/양끝 limit/heartbeat를 모든 운전에서 감시하고 hardware permit을 해제해야 한다. ADC를 ESP가 소유하면 Pi 전달 adapter가 필요하며, SKR 취득을 유지하면 별도 guard 취득 경로를 설계해야 한다. 두 SCLK master를 직결하지 않는다. [제어 검토](../../../artifacts/single3030-redesign-20261129/research/control-review.md)

**신율계:** Epsilon 3542의 제조사 class 0.5 선언과 한국 공식 대표 ISG는 확인했지만 가격은 없다. YYU-75/10은 정확 제조사 등급/range 미확인으로 선정하지 않았다. DIY LVDT/카메라/칼리퍼는 class 1 검증 없이 대체 승인할 수 없다. 폭발적으로 분해되는 CF 유사 재료/비강성 grip 등에는 제조사가 파단 전 제거를 요구하므로 +50% range만으로 파단까지 장착 승인하지 않는다. [신율계 제조사](https://www.epsilontech.com/products/axial-extensometer-model-3542/), [한국 대표](https://www.epsilontech.com/south-korea/), [소싱 근거](../../../artifacts/single3030-redesign-20261129/research/extensometer-sourcing.md)


## 구매·가공 전에 닫아야 하는 접속부

| 항목 | 현재 상태 / 필요한 확인 |
|---|---|

| 감속기 pilot·홀·키 | 정확 MG23-G5-D8 승인도가 없다. 모터의 47.14 mm 패턴을 감속기 출력측에 복사하지 않는다. |

| 모터↔감속기 어댑터 | 최신 후보는 **9.0±0.1 mm**. 21±1 mm 축의 유효 돌출 10.9~13.1 mm는 8~14 mm 창 안이지만 pilot·볼트 engagement·강도는 미승인이다. 구 7 mm 개념을 대체한다. |

| CAS 나사 접속 | M18×1.5 유효 나사 깊이, 스터드 길이/engagement, jam nut와 셀 몸체 간 간섭·편심 한계가 미확정이다. |

| 스크루 축단 | WBK17DF용 Ø17 저널/M17×1/E1=81 mm. **81 mm는 Ø15 커플링 축 길이를 포함한 전체 가공 길이가 아니다.** Ø15 축 길이·relief/fillet·전체 공차가 남는다. 표준 BK20 가공축 대체 금지. |

| 커플링 | 정확 Ø14/15 보어, 키, 삽입 깊이, 축단 길이, 체결과 슬립 ≥15 N·m가 미확정이다. 본체 정격만으로 조립체를 승인하지 않는다. |

| 그립 | 10 kN 유지·slip·접촉 압력·조기 파단·정렬·연결구/재질/체결 검증이 없다. 직접 CNC 그립도 검증에서 제외되지 않는다. |

| 레일·체결 | combined moment와 설치 직진도, 실물 등급, 최종 80 mm 전 구간 간섭·하드스톱을 검증한다. MGN12H 탭 깊이 3.5 mm에 맞춰 볼트 길이를 정한다. |

| 제어·ISO | 정확 SKR revision, 외장 driver 논리/AFE/guard/차단 실회로, 최종 ISO 시편표·force/strain 교정·조건·보고가 남아 있다. |


## 구매합계 밖의 직접 제작 목록

| 부품 | 구매합계 처리 |
|---|---|

| 보유 3030, 700 mm 한 개 | 0원 구매. 실물 합금/단면/정격은 미확정이며 주반력 구조로 강도 credit을 주지 않음. |

| 독립 강재 spine 650×100×20 mm·양끝 reaction adapters | 직접 CNC 재료/가공비는 합계 밖에서 관리. S355J2+N 재질 후보와 실제 재질증명·도면·강도는 별도. |

| motor bed·9 mm 센터링 adapter·분할 pull sleeve·그립/jaws | 직접 CNC 부품으로 별도 관리. 기능 치수와 접속 승인 전 가공 금지. |

| foot·limit mount·electronics case 등 출력물 | 출력비 제외. 주하중 부품의 강도 승인으로 사용하지 않음. |

| Q2 레일 | 철회한 구성. 이번 설계에 사용하지 않음. |


스크루 축단은 직접 CNC 가공 가능성이 승인되지 않았고 외부 정밀 가공이 필요하면 D04 견적에 포함해야 한다. steel spine·adapter의 연결 강성, 국부 변형, 편심, 그립 및 파단 충격까지 실제 정격의 근거가 필요하다.

유료 규격 구매·업체 문의·주문·실기 연결은 하지 않았다. 이 문서는 필수 미견적 항목이 남은 구매 검토표이며 **80만 원 미만 확정 견적이나 ISO 성적서가 아니다.**
