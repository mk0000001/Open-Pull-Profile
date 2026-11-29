# 단일 3030 인장 시험기 제어 검토

조사일: 2026-11-29 KST. 범위: 공식 문서·공식 저장소 읽기, 계산, 제어 요구사항 및 시험 사례 정리. 실제 보드·프린터·네트워크 접속, 모션, 설정 변경, 배선, 플래시, 구매는 수행하지 않았다. 기존 파일을 변경하지 않았다.

**판정: Raspberry Pi + SKR Mini E3 + Klipper를 주축으로 유지할 수 있다.** 한 모터의 변위 운전과 로드셀 원시 기록은 현행 Klipper에 필요한 기반이 있다. 그러나 기본 `load_cell`과 `manual_stepper` 설정만으로 2 kN 인장 시험기의 모든 운전 상태에 대한 과부하·센서 상실·양끝 리미트·호스트 상실 정지를 보장하지 않는다. 전체 운전용 로컬 감시와 독립 하드웨어 차단이 추가 요구사항이다. ESP는 전체 주제어 대체품으로 당장 필요하지 않으며, SKR MCU의 감시 확장을 하지 않을 때 별도 감시기로 사용할 수 있다.

## 1. 확인 기준과 요구사항

- Klipper 공식 `master` 확인 커밋: `e6c3e65fd583f2759f60dbec20a559e45d08fbd3`, 커밋 시각 `2026-11-28T02:12:55Z`.
- BTT 공식 SKR Mini E3 저장소 확인 커밋: `d7fd822006628143222d1c3c8cdea85ffee29e66`, `2025-07-09T12:19:22Z`.
- 계획 조건: 단일 3030 프레임, 보유 Q2 레일, 한 모터, 목표 최대 시험하중 2000 N, 약 23 °C. 보드 실물 버전, 모터·감속기·스크루 리드·실제 스트로크는 아직 미확정이다.
- 최신 사용자 조건에 따라 CAS SBA 신품, 사용하중 대비 30% 용량 여유를 적용하면 요구 정격은 `2000 × 1.30 / 9.80665 = 265.126 kgf` 이상이다. 공개 용량군 200 다음 500 kgf이므로 SBA-500L을 설계 후보로 본다. 500 kgf는 4903.325 N이고 2000 N은 센서 정격의 약 40.79%이다. 이 계산은 프레임·그립·조인트·구동계의 2 kN 성능 증명이 아니다. [S9]

## 2. 현행 Klipper의 로드셀 및 기록 기능

| 기능 | 확인 내용 | 설계상 의미 |
|---|---|---|
| `load_cell` | 독립 디지털 저울 객체, calibration/tare/orientation, 원시 counts 및 힘 변환 지원 | 히터·프린터 Z 프로브를 구성하지 않아도 힘 취득 기반으로 사용 가능 |
| HX711 | 10/80 SPS, A-128/A-64/B-32 | 저속 취득 후보. RATE는 실제 배선과 일치해야 하며 설정만으로 하드웨어 속도가 바뀌지 않음 |
| HX717 | 10/20/80/320 SPS, A-128/B-64/A-64/B-8 | HX711보다 빠른 기록 후보. 실제 모듈의 RATE 배선 확인 필요 |
| CS1237 | 10/40/640/1280 SPS, gain 1/2/64/128, 기본 640 SPS | 빠른 2선 후보. DOUT은 초기 설정 때 양방향이므로 단방향 레벨 시프터를 그대로 쓰면 안 됨 |
| ADS1220 | 공식 backend 존재. 최대 2000 SPS, 기본 660 SPS, SPI+DRDY | 아날로그 5 V와 디지털 3.3 V를 나눌 수 있는 칩 후보. 실제 모듈·reference·gain·배선은 별도 검증 |

지원 여부와 속도는 고정 커밋의 `hx71x.py`, `cs1237.py`, `ads1220.py` 및 Config Reference에서 확인했다. 두 bit-bang 핀은 같은 MCU에 있어야 한다. [S1][S2][S3][S4]

`load_cell/dump_force`는 각 샘플의 `time`, `force (g)`, `counts`, `tare_counts`를 전달하며 errors/overflows도 전달한다. 힘의 SI 변환은 `F_N = force_g × 0.00980665`이다. calibration/tare가 준비되지 않으면 힘이 `None`일 수 있으므로 counts만 존재한다고 운전을 허용하면 안 된다. [S5]

**API 문서와 소스 차이:** API 문서 예시는 `params.sensor`를 사용하지만 고정 커밋의 `LoadCell`은 mux key를 `load_cell`로 등록한다. `[load_cell force]` 객체라면 소스 기준 요청은 다음과 같다. 실제 연결 검증 전에는 계약이 확인된 것으로 취급하지 않는다. [S5][S6]

```json
{"id":1,"method":"load_cell/dump_force","params":{"load_cell":"force","response_template":{"stream":"force"}}}
```

HX71x, CS1237 및 ADS1220 backend의 host batch 간격은 0.10 s이다. 예를 들어 640 SPS는 약 1.5625 ms 간격으로 샘플을 얻되 약 100 ms 묶음으로 호스트에 처리·전달하는 구조다. 샘플링 속도, 전송 묶음 빈도, UI 갱신, 정지 지연을 같은 수치로 쓰면 안 된다. Linux/USB 지연과 overflow가 더해질 수 있고 실측되지 않았다. [S2][S3][S4]

`force_g` 상태값은 원시 샘플의 이동 평균이다. 고정 커밋의 버퍼는 `int(SPS/2)`로 약 0.5초이며, Load Cells 문서는 1초 평균이라고 설명한다. 이 차이를 숨기지 않고 원시 스트림으로 데이터 계약을 확인해야 한다. 상태 polling·매크로 평균값은 빠른 피크 검출의 근거가 아니다. HX71x host backend는 일부 오류에서 센서를 재시작하므로 오류 누적치 감소/리셋도 기록 무효화 조건으로 다루는 편이 안전하다. [S5][S2][S7]

## 3. 프로브 안전장치와 시험기 정지의 구분

`load_cell_probe`는 프린터 Z 프로빙용이다. `force_safety_limit`는 **그램 힘**이며 허용 범위는 100~10000 g, 기본 2000 g이다. 기본 2000 g는 19.6133 N, 최대 10000 g도 98.0665 N이다. `2000`을 넣어 2000 N 과부하 감시로 사용할 수 없다. 프로브 구현은 Z steppers를 찾고 탭 직전 tare/filter/trigger를 설정한다. [S8]

`src/trigger_analog.c`의 raw range·필터 overflow·센서 timeout·힘 trigger는 `TA_CAN_TRIGGER`가 활성화된 homing/probing 구간에 실행된다. 평상시에는 즉시 반환하고, 오류 처리는 해당 trsync/homing 경로를 중단한다. 따라서 이 기능이 일반 조그·복귀·인장 주행 중 항상 작동한다고 해석하면 안 된다. `trigger_analog.py`도 `home_start`에서 arm하고 `home_wait` 후 clear한다. [S10][S11]

| 위험/상태 | 기본 경로의 확인된 범위 | 추가 설계 요구 |
|---|---|---|
| 과부하 | probe safety는 arm된 프로빙 전용 | 로컬 raw-force 상·하한을 모든 모터 허용 상태에 적용, latch 후 queue 폐기/구동 차단 |
| ADC 통신 끊김·샘플 중지 | probe 중 MCU sample monitor. 일반 스트림은 이것과 동일하지 않음 | 로컬 마지막 정상 샘플 시각, ADC 오류, saturation, 샘플 순서, 초기 안정화 검사 |
| 로드셀 아날로그 선 분리 | ADC가 계속 그럴듯한 수를 낼 수도 있음 | 단선/단락 진단 회로 또는 진단 가능한 계측기, 브리지/여기 감시. 소프트웨어 stale 검사만으로 모든 선 단선을 검출하지 못함 |
| 방향·센서 부호 오류 | orientation 설정 가능하나 실제 방향 검증은 아님 | 무시편·저하중 commissioning에서 모터 방향, 실제 변위, 힘 부호를 독립 확인. 런타임 명령 방향과 위치/힘의 불일치를 latch. 실제 위치센서가 없으면 미끄러짐/역방향을 확실히 관측하지 못함 |
| 하단/상단 limit | manual homing endstop은 STOP_ON_ENDSTOP 이동에서 작동 | 별도 두 NC 채널과 전체 운전 감시. 방향별 제한과 단선 검출, hardware chain을 함께 설계 |
| host↔MCU 통신 상실 | 살아 있는 host는 MCU timeout을 감지하고 shutdown 요청. 케이블이 끊기면 그 요청 전달 불가 | 로컬 heartbeat deadline 및 외부 inhibit. 이미 queue된 이동/전류가 남는 경우까지 시험 |
| Pi 프로세스/전원 상실 | heater 확인 주기에 의한 FAQ의 약 3초 정지는 활성 heater 조건 설명 | 히터 없는 시험기에 같은 보장을 옮기지 말 것. 별도 heartbeat lease를 구현·시험 |
| 긴 이동 중 사용자 중단 | `emergency_stop` API가 shutdown 요청. 일반 PAUSE/cancel G-code는 대기 명령 뒤에 처리될 수 있음 | host stop은 emergency endpoint를 사용하되 물리 E-stop/로컬 guard를 독립 유지 |

MCU shutdown 자체는 `stepper_shutdown`에서 queue를 비우고 stepper를 정지한다. 이것은 **shutdown이 제때 발생한 뒤**의 동작 근거이며, 모든 결함에서 shutdown을 제때 발생시킨다는 증거가 아니다. 정지 직후 수직 축이 낙하하거나 시편의 탄성 에너지가 방출되는 문제는 brake/포획 구조/구동계로 해결해야 한다. 스크루의 자기 잠김은 미확정이다. [S12][S13][S14][S15]

## 4. 한 축 모션과 최소 제어 아키텍처

`[printer] kinematics: none` + `[manual_stepper crosshead]` + 해당 TMC2209 설정 + `[load_cell force]` 조합을 설계 기반으로 삼을 수 있다. 수평/수직이라는 설치 방향 자체는 manual_stepper의 소프트웨어 축 구성에 영향을 주지 않는다. 수직 설치의 중력 하중과 전원 상실 거동은 별도 기계 요구사항이다. 기본 probe를 시험 동작으로 변환할 이유는 없다. [S1][S16]

현행 manual_stepper에는 `position_min/max`가 있지만 `SET_POSITION`으로 기준을 바꿀 수 있고 기본값은 제한 없음이다. 실제 homed 상태와 실제 위치를 자동 보증하지 않는다. `SYNC=1` 긴 MOVE 뒤에 PAUSE/리미트 polling G-code를 보내면 빠른 정지가 보장되지 않는다. `SYNC=0`도 안전장치가 아니다. 제어 서비스는 모든 HOME/JOG/RETURN/TEST 이동을 하나의 허가 게이트로 통과시키고 임의 raw command를 정상 운전 UI에서 노출하지 않아야 한다. 이것만으로 물리 interlock이 대체되지는 않는다. [S16]

**권장 구성**

1. Pi: Klipper host, 실험 상태기계/로그/UI. 원시 시간·counts·tare·calibration ID·힘·오류·명령 변위·정지 사유를 보존한다. 명령 변위는 extensometer 측정 strain으로 표시하지 않는다.
2. SKR: 한 TMC2209 축의 step/dir, 두 limit 입력, 공식 지원 ADC 취득. 동일 MCU에 센서/스텝퍼를 모으면 동기화·통신 경계를 줄일 수 있다.
3. 로컬 guard: (A) SKR Klipper MCU에 별도 전체 운전 guard를 TDD로 구현하거나, (B) 독립 ESP/계측 guard가 힘·ADC 건강·양끝 limit·host heartbeat를 판단하여 하드웨어 inhibit를 유지한다. **A/B 어느 쪽도 현재 구현·실기 검증된 상태가 아니다.**
4. 물리 체인: 수동 재설정되는 E-stop, NC limit/단선 감시, fail-deny hardware power/inhibit, 필요한 경우 수직 축 유지/브레이크. SKR 통합 TMC enable은 MCU 출력과 직결되어 있으므로 외부 출력을 무작정 병렬 연결하지 않는다. 릴레이의 DC 차단 용량·접점 용착·역기전력·브레이크 시퀀스는 실제 회로 설계 때 검증한다.

guard의 허가 조건은 boot/reset 시 false이다. sensor calibration/tare/연결/샘플 freshness/부호/limit/heartbeat/설정범위를 확인한 뒤에만 motion을 허용한다. 결함은 `FAULT_LATCHED`로 이동하고 자동 복귀·자동 재가동·힘이 걸린 상태의 재tare를 금지한다. 정상 정지 후 위치 신뢰가 사라졌으면 재home을 요구한다. 물리 limit 접근 시 무조건 역방향 자동 이동하지 않는다.

ESP는 현행 공식 `src/Kconfig`의 지원 MCU 목록에 없다. ESP-IDF 독립 감시 프로그램은 가능하지만 “공식 Klipper 추가 MCU”로 간주하면 안 된다. watchdog은 자기 프로그램의 정지/부팅 오류를 다루는 수단이며 host heartbeat 검사는 따로 필요하다. reset/전원 상실 시 외부 pull과 relay 회로가 inhibit 상태를 유지해야 한다. [S17][S18]

ADC에 두 개의 SCLK master를 동시에 연결하지 않는다. ESP가 primary ADC를 소유하면 Pi에 힘 스트림을 내보내는 별도 프로토콜/adapter가 필요하다. Klipper ADC와 별도 guard ADC가 동일 브리지를 읽는 안은 하나의 여기원만 사용하고 입력 loading·접지·진단·필터를 검증해야 한다. ESP를 추가했다는 사실만으로 독립 안전이 성립하지 않는다.

정지 허용 시간은 임의로 확정할 수 없다. 설계 검토식은 `추가 변위 ≤ v × (샘플 지연 + 판정 지연 + 전송/출력 지연) + v²/(2a)`와 시험체·기계의 유효 강성에 따른 추가 힘이다. 파단/급격한 강성 변화·모터 stall·coast/브레이크는 이 단순식 밖의 실측 항목이다. 최대 목표 2 kN와 hard trip 값, 허용 overshoot는 프레임/그립의 검증 하중과 함께 정해야 한다.

## 5. SKR Mini E3 V3.0 가정 연결 후보

다음은 **실물 V3.0 확인 전 사용 금지인 후보**이다. BTT의 V3.0 핀맵과 3쪽 회로도를 함께 확인했다. 로직 전압은 3.3 V이다. 전원 핀의 5 V와 GPIO 허용 레벨은 서로 다른 항목이다. [S19][S20][S21]

| 역할 | 후보 | 충돌/검증 조건 |
|---|---|---|
| 단일 X driver | STEP PB13, DIR PB12, EN PB14 | 극성은 실제 모터 방향 및 enable 테스트로 확정 |
| X TMC UART | RX PC11, TX PC10, address 0 | 보드의 다른 TMC들도 공유하는 UART이므로 ADC로 재사용 금지 |
| 하단/상단 limit | PC0 / PC1 | 실제 NC 배선·극성·단선·debounce 확인. DIAG 점퍼를 제거/분리하는 실제 절차는 보드 확인 후 확정 |
| HX71x/CS1237 2선 | EXP1_1 PB5 SCLK, EXP1_2 PA15 DOUT | LCD/부저/encoder 미사용. CS1237 DOUT은 양방향. 같은 SKR MCU 핀. 모듈 레벨 확인 전 직결 금지 |
| ADS1220 대안 | software SPI: PB5 SCLK, PA15 MOSI, PA9 MISO, PA10 CS; PD6 DRDY | LCD/TFT 미사용 조건. source상 software SPI 지원, 실제 throughput·핀 mux는 미검증 |
| ADC logic 전원 | SPI header의 3.3 V/GND 검토 | 소비전류·아날로그 noise·레귤레이터 용량/공통접지 실측 필요 |

PB8/PB9는 보드 EEPROM I²C와 연결되므로 단순 “남는 EXP 핀”으로 보지 않는다. PA11/PA12는 USB, PA5/6/7과 PD9는 SD/SPI와 관련되므로 우선 후보에서 제외한다. PA1/PC14는 probe header에 노출되지만 다른 기능 및 PC14 output 조건 확인이 필요하여 위 EXP 후보를 우선한다. 회로도상 PC14 PROBE에는 TVS가 있으며 X/Y/Z/E0-stop의 0.1 μF 필터와 혼동하지 않았다. [S20][S21]

`run_current`는 Klipper에서 A RMS이다. 공식 보드 sample의 0.580 A는 원래 프린터 예시값이며 이 시험기의 전류 설정값이 아니다. 모터 정격 전류의 peak/RMS 정의, 권선 연결, 구동 전압, screw lead, 감속비, 목표 속도에서의 토크 곡선, 냉각 및 driver 경고를 확인해야 한다. 정적 holding torque만으로 2 kN 구동을 승인할 수 없다. Klipper는 hold_current 생략을 권하며 spreadCycle의 토크/위치 정확도 이점을 설명한다. 보드 회로도 sense 저항은 0R11이며 실제 버전과 실물 값을 확인한다. [S19][S21][S22]

## 6. CAS SBA 여기와 ADC 호환성

SBA 원제조사 카탈로그에는 정격 출력 3.0 ± 0.3 mV/V, 권장 여기 10 V, 최대 15 V가 기재된다. **권장 10 V라는 표기만으로 5 V에서 작동 불가라고 결론 내릴 수 없다.** 카탈로그는 SBA-500L의 5 V 성능을 명시적으로 보증하지 않으므로 CAS 확인 및 실제 calibration/noise/creep 검증이 남는다. CAS 본사 CI-2001A/B 제품은 5 V 여기를 명시하지만 SBA와의 구체적 조합 호환 증거는 확인하지 못했다. 해당 인디케이터를 SBA 호환이 입증된 부품으로 BOM 확정하지 않는다. [S9][S23]

HX711 원제조사 데이터시트는 AVDD/VSUP 최대 동작 5.5 V, 입력 common-mode `AGND+1.2 V`~`AVDD−1.3 V`, differential full-scale `±0.5 × AVDD/gain`을 제시한다. [S24]

- SBA를 0~10 V로 여기하면 정상 균형 브리지의 두 signal 입력은 약 5 V common-mode이다. 5 V HX711의 상한 3.7 V를 넘는다. 외부 10 V 여기를 공급하고 signal만 HX711에 직결하는 안은 허용하지 않는다.
- 5 V AVDD, gain 128의 full-scale은 ±19.531 mV이다. SBA 3 mV/V의 10 V 여기 정격 출력 30 mV는 이 범위도 넘는다. 다만 500 kgf 센서의 **2000 N** 지점은 nominal 12.2366 mV이므로 그 지점의 differential 범위만 보면 들어간다. common-mode 위반은 여전히 해결되지 않는다.
- SBA를 5 V로 여기하는 조건부 안은 정격 nominal 15 mV, 2000 N에서 6.1183 mV, common-mode 약 2.5 V이다. 전기적으로 HX711 입력 범위에 들어갈 수 있다. 최대 sensitivity 3.3 mV/V, zero offset, pre-load, overload 여유와 실제 AVDD(일부 모듈은 약 4.3 V)를 모두 계산해야 한다. 24 bit 표기는 실효 force resolution 보증이 아니다.
- HX711 DVDD는 MCU와 같은 3.3 V가 원칙이다. AVDD와 DVDD를 분리하지 않고 전부 5 V에 묶은 모듈은 바로 연결하지 않는다. HX717/CS1237도 실제 회로의 logic 레벨 확인이 필요하다. [S24]

**ADC 대안:** CAS가 5 V 여기를 확인해 주면, AVDD 5 V/DVDD 3.3 V와 외부 ratiometric reference를 구현한 ADS1220을 공식 Klipper backend와 함께 검토할 수 있다. ADS1220도 10 V common-mode 브리지의 직결 해결책은 아니다. 10 V 여기를 유지해야 하면 INA818급 계측 증폭기/공통모드 변환 + 보호·필터 + ADS1220의 허용 입력범위에 맞춘 회로, 또는 10 V excitation과 적정 속도·진단 출력을 지원하는 완제품 계측 프런트엔드가 필요하다. INA818+ADS1220은 기능 구성 후보이지 검증된 회로·구매 선정이 아니다. reference 비율·증폭/offset·common-mode/output swing·온도 drift·단선 진단을 함께 설계해야 한다. [S25][S26][S27]

## 7. TDD 및 검증 사례

이 보고서는 production 코드를 추가하지 않았다. 아래 기대 결과를 먼저 실패하는 테스트로 만들고 상태기계/수치 연산을 구현한다. host simulation 통과와 실제 MCU·센서·기계 정지를 구분해 기록한다.

| ID | 입력/고장 주입 | 기대 결과 |
|---|---|---|
| CT01 | boot/reset 직후 MOVE | 모든 방향 구동 거절, inhibit false |
| CT02 | calibration/tare 누락, force None/NaN/Inf | arm 거절 및 명확한 사유 |
| CT03 | g→N 변환 ±1000 g | ±9.80665 N, 단위 혼동 없음 |
| CT04 | 2000 N 및 30% 여유 계산 | 최소 265.126 kgf, 200 kgf 거절, 500 kgf 후보 |
| CT05 | hard force 한계 직전/동일/직후, 양 부호 | 정의된 포함 경계에서 latch, queue 폐기 및 inhibit 해제 요청 |
| CT06 | 100 ms batch 안의 짧은 피크 | 평균만 사용해 놓치지 않음. 원시 전체 sample 검사 |
| CT07 | stale·미래·역순·중복 timestamp | 설정된 freshness 계약 위반에서 운전 정지/로그 무효 |
| CT08 | ADC errors/overflow 증가 또는 오류 counter reset | arm 거절 또는 fault latch, 자동 센서 restart를 정상 데이터로 숨기지 않음 |
| CT09 | ADC saturation, stuck-low/high DOUT, 샘플 없음 | timeout/rail 조건으로 fault. analog wire-open의 plausible 값을 검출하지 못하는 한계도 별도 시험 |
| CT10 | HOME/JOG/RETURN/TEST 각각에서 force fault | 네 모드 모두 동일한 guard를 통과하며 stop |
| CT11 | 하단/상단 NC 개방·단락·둘 다 활성 | 정의된 fault와 방향 게이트. 단락 등 미검출 고장은 진단 범위로 명시 |
| CT12 | homed 전 정상 좌표 MOVE, SET_POSITION 우회 | 정상 운전 서비스가 거절. raw Klipper 직접 접근 경계도 명시 |
| CT13 | soft min/max와 반대 방향 명령 | 범위 밖 이동 거절, 기준값 변경으로 권한 복구 불가 |
| CT14 | 모터 DIR/센서 sign 반전 | 저하중 commissioning 검증 실패, arm 불가. encoder 없는 관측 한계 기록 |
| CT15 | Pi heartbeat 중지, USB 단절, Pi kill, Pi 전원 제거 | guard의 로컬 lease 만료로 hardware inhibit. host stop 전송 성공에 의존하지 않음 |
| CT16 | 긴 queued MOVE 도중 fault/사용자 stop | G-code drain을 기다리지 않고 로컬 trip; API 보조 stop/queue purge 확인 |
| CT17 | fault 후 센서 정상 회복/재연결 | fault 유지. 수동 reset/새 건강검사 전 재시작 없음 |
| CT18 | 시편 하중이 남은 상태에서 tare/reset | 거절. tare로 overload를 숨길 수 없음 |
| CT19 | ESP/guard reset·watchdog·전원 상실·부팅 | 외부 회로가 motor permit을 유지하지 않음 |
| CT20 | 여러 fault가 같은 tick에 발생 | 원인 보존·정지 우선·출력에 순간 enable glitch 없음 |
| CT21 | API params.sensor vs params.load_cell | 고정 버전의 실제 endpoint 응답을 계약시험. force/counts/tare/error/header 필드 검사 |
| CT22 | 10/80/320/640/1280 SPS 및 속도 불일치 | 실제 timestamp/sample 수·손실·overflow 측정. 숫자만 설정하여 속도 보장하지 않음 |
| CT23 | 10 V bridge→5 V ADC 잘못된 설계 입력 | common-mode 위반 reject. 5 V conditional 안과 혼동하지 않음 |
| CT24 | 3.3/5 V module, CS1237 DOUT 양방향 | 전압/방향 요구 mismatch reject. 실제 모듈 측정은 별도 |
| CT25 | 보드 V2/V3/V3.0.1 및 핀 중복 | 확인 전 배선/flash 산출물 release 거절, TMC/UART/EEPROM/USB 충돌 검사 |
| CT26 | driver 경고/과열/전류 설정 오류 | 시험 정지·fault latch, 자동 전류 증대로 재시도하지 않음 |
| CT27 | 물리 E-stop/limit/릴레이 failure·수직 전원 상실 | host/MCU 상태와 독립 차단·축 유지·정지 거리/시간/힘 overshoot 실측 |

실기 release 전 확인 항목: 실제 CAS 모델과 5 V 제조사 확인, 데이터 품질/다점 교정·히스테리시스·23 °C drift, analog 단선 진단 범위, 보드 버전·전압·핀 확인, 모터 current/토크-속도/온도, 모든 모드의 양끝 limit/E-stop/통신 상실 시험, 최악 정지 시간·거리·힘 peak, 수직 축 거동, 차단 회로 failure mode. 현재 이 중 어느 것도 실기 검증 완료로 표시하지 않는다.

## 8. 공식 자료

- S1 [Klipper Config Reference](https://www.klipper3d.org/Config_Reference.html#load_cell)
- S2 [고정 HX71x source](https://github.com/Klipper3d/klipper/blob/e6c3e65fd583f2759f60dbec20a559e45d08fbd3/klippy/extras/hx71x.py)
- S3 [고정 CS1237 source](https://github.com/Klipper3d/klipper/blob/e6c3e65fd583f2759f60dbec20a559e45d08fbd3/klippy/extras/cs1237.py)
- S4 [고정 ADS1220 source](https://github.com/Klipper3d/klipper/blob/e6c3e65fd583f2759f60dbec20a559e45d08fbd3/klippy/extras/ads1220.py)
- S5 [고정 LoadCell source](https://github.com/Klipper3d/klipper/blob/e6c3e65fd583f2759f60dbec20a559e45d08fbd3/klippy/extras/load_cell.py)
- S6 [Klipper API Server](https://www.klipper3d.org/API_Server.html#load_celldump_force)
- S7 [Klipper Load Cells](https://www.klipper3d.org/Load_Cell.html)
- S8 [고정 LoadCellProbe source](https://github.com/Klipper3d/klipper/blob/e6c3e65fd583f2759f60dbec20a559e45d08fbd3/klippy/extras/load_cell_probe.py)
- S9 [CAS 작성 SBA 카탈로그](https://www.caskorea.co.kr/data/item/1615273098/SBACATALOG.pdf)
- S10 [고정 MCU trigger_analog source](https://github.com/Klipper3d/klipper/blob/e6c3e65fd583f2759f60dbec20a559e45d08fbd3/src/trigger_analog.c)
- S11 [고정 host trigger_analog source](https://github.com/Klipper3d/klipper/blob/e6c3e65fd583f2759f60dbec20a559e45d08fbd3/klippy/extras/trigger_analog.py)
- S12 [고정 MCU 연결/timeout source](https://github.com/Klipper3d/klipper/blob/e6c3e65fd583f2759f60dbec20a559e45d08fbd3/klippy/mcu.py)
- S13 [고정 MCU stepper shutdown source](https://github.com/Klipper3d/klipper/blob/e6c3e65fd583f2759f60dbec20a559e45d08fbd3/src/stepper.c)
- S14 [Klipper FAQ: Pi crash와 heater 확인](https://www.klipper3d.org/FAQ.html#will-the-heaters-be-left-on-if-the-raspberry-pi-crashes)
- S15 [Klipper emergency_stop API](https://www.klipper3d.org/API_Server.html#emergency_stop)
- S16 [고정 ManualStepper source](https://github.com/Klipper3d/klipper/blob/e6c3e65fd583f2759f60dbec20a559e45d08fbd3/klippy/extras/manual_stepper.py)
- S17 [고정 Klipper MCU architecture Kconfig](https://github.com/Klipper3d/klipper/blob/e6c3e65fd583f2759f60dbec20a559e45d08fbd3/src/Kconfig)
- S18 [Espressif ESP-IDF watchdog 문서](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/system/wdts.html)
- S19 [고정 공식 SKR Mini E3 V3.0 Klipper 예시](https://github.com/Klipper3d/klipper/blob/e6c3e65fd583f2759f60dbec20a559e45d08fbd3/config/generic-bigtreetech-skr-mini-e3-v3.0.cfg)
- S20 [BTT 공식 V3.0 PIN PDF](https://github.com/bigtreetech/BIGTREETECH-SKR-mini-E3/blob/d7fd822006628143222d1c3c8cdea85ffee29e66/hardware/BTT%20SKR%20MINI%20E3%20V3.0/Hardware/BTT%20E3%20SKR%20MINI%20V3.0_PIN.pdf)
- S21 [BTT 공식 V3.0 schematic PDF](https://github.com/bigtreetech/BIGTREETECH-SKR-mini-E3/blob/d7fd822006628143222d1c3c8cdea85ffee29e66/hardware/BTT%20SKR%20MINI%20E3%20V3.0/Hardware/BTT%20E3%20SKR%20MINI%20V3.0_SCH.pdf)
- S22 [Klipper TMC drivers/current 문서](https://www.klipper3d.org/TMC_Drivers.html)
- S23 [CAS 본사 CI-2001A/B 제품](https://www.cas.co.kr/integration/read.jsp?code=202006241bffcadd50&no=170&reqPageNo=1)
- S24 [AVIA 작성 HX711 데이터시트, 모듈 공급사 SparkFun 원문 호스팅](https://cdn.sparkfun.com/datasheets/Sensors/ForceFlex/hx711_english.pdf)
- S25 [TI ADS1220 데이터시트 Rev D](https://www.ti.com/lit/ds/symlink/ads1220.pdf)
- S26 [TI INA818](https://www.ti.com/product/INA818)
- S27 [TI: INA의 common-mode 변환 원리](https://www.ti.com/document-viewer/lit/html/SSZT428/GUID-DC14DBE8-FFBE-4F98-ACA3-C9141EDEF962)
- S28 [BTT 공식 V3.0 사용자 설명서](https://github.com/bigtreetech/BIGTREETECH-SKR-mini-E3/blob/d7fd822006628143222d1c3c8cdea85ffee29e66/hardware/BTT%20SKR%20MINI%20E3%20V3.0/Hardware/BTT%20SKR%20MINI%20E3%20V3.0%20user%20manual.pdf)

출처 범위: Klipper/BTT/CAS/Espressif/TI의 작성 문서·저장소 및 AVIA 원문 데이터시트만 기술 근거로 사용했다. 공개 고객 문의나 판매자 설명은 SBA/인디케이터 조합 호환성의 증거로 사용하지 않았다.
