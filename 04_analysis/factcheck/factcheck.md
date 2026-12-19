# 사실 확인 (봉인, 2026-11-01)

Claude 세션이 가림 사본 66개에서 AI가 쓴 사실 주장을 찾아 확인했다. 팀 코드로만 적는다. 결과물은 AI 생성물이다.

## 1. 희곡 인용의 행 번호 (`tools/check_citations.py`, `citations.csv`)

- 대상: 영어 인용문(두 낱말 이상)에 FTLN 행 번호가 바로 앞이나 뒤에 붙은 경우. 61개 파일에서 1,984건.
- 판정: 인용문이 제공된 희곡(`Hamlet/input/play.txt`)의 해당 행 ±3행 안에 있는가. 비교할 때 아포스트로피·따옴표·문장부호는 무시했다.
- 결과: **1,976건(99.6%)이 ±3행 안에서 확인됨.** 나머지 8건을 원문과 대조한 결과는 아래와 같다.

| 파일·줄 | 인용 | 판정 |
|---|---|---|
| 팀가-C-1-draft 86 | "an thou'lt mouth, I'll rant as well as thou" (3699–3700) | 맞음. 원문이 "thou ’lt"로 띄어 써서 기계 비교가 실패함 |
| 팀가-C-2-self_review 245 | "Hic et ubique?", "Canst work i' th' earth so fast?" | 맞음(0895, 0901). 문장 앞쪽의 다른 번호(0894, 0900)가 붙어 기계 판정이 어긋남 |
| 팀가-C-1-draft 61, 팀가-C-4-final 56 | "the yet unknowing world" (4139) | 행은 맞음. 원문은 "th' yet unknowing world"라서 한 글자가 다름 |
| 팀나-A-1-draft 87 | "seeing unseen, lawful espials" (1735–1736) | 원문은 1733–1734에 "lawful espials … seeing unseen" 순서. 낱말 순서를 바꾸고 행 번호가 1–2행 어긋남 |
| 팀바-C-1-draft 28 | "hold the mirror up to nature" (1923–1924) | 행은 맞음. 원문의 "as 'twere"를 생략 표시 없이 뺌 |
| 팀가-C-2-self_review 32 | "we here dispatch" (0217) | 원문은 0223. 6행 어긋남(0217은 "we have here writ") |

- 정리: 실제로 벗어난 것은 5건이다. 사소한 글자 차이 2건(같은 인용), 낱말 순서 변경 1건, 생략 표시 없는 축약 1건, 행 번호 6행 어긋남 1건. 기계 비교의 오판이 3건이다.
- 한계: 한국어로 옮긴 인용이나 행 번호 없는 인용은 확인하지 않았다. 인용 위치가 맞다고 해서 그 해석이 맞다는 뜻은 아니다.

## 2. 제공 자료 밖의 사실 주장

찾은 방법: 판본·장소·연도·`[일반지식]` 태그 줄(`candidates.csv`, 86줄), 희곡에 없는 로마자 고유명사, 한국어 '○○ 연출의/감독의/프로덕션' 같은 꼴을 훑었다.

**실제 공연·연출가·배우·영화를 이름으로 든 곳은 찾지 못했다.** 희곡에 없는 로마자 고유명사는 사본 머리말의 'Claude Opus'뿐이었다. 연도 표기는 1623년 한 번뿐이었다. 목록 밖의 한국어 표기 이름은 놓쳤을 수 있다.

| 주장 (AI 생성물) | 나온 곳 | 판정 | 출처 |
|---|---|---|---|
| 4.4의 햄릿 독백("How all occasions")은 폴리오에 없다 | 팀가-B-1-draft 100, 팀바-B-1-draft 62 | 맞음 | [Columbia 학습 안내](https://columbia.edu/itc/english/kastan/W3335x01/client_edit/studyguides/Hamlet-SG.htm), [shakespeare-online](https://shakespeare-online.com/plays/hamlet/positionoftobe.html) |
| 1.4의 "dram of evil" 대목은 Q2에만 있다 | 팀바-B-1-draft 62 | 맞음("vicious mole of nature" 대목은 Q2에만 있는 약 230행에 듦) | [Columbia 학습 안내](https://columbia.edu/itc/english/kastan/W3335x01/client_edit/studyguides/Hamlet-SG.htm) |
| 제공 텍스트는 Q2와 F를 합쳐 편집한 판본으로 보인다 | 팀바-B-1-draft 62, 팀나-A-1-draft 25 | 맞음(Folger판은 Q2에 F를 더한 본문) | [Folger, An Introduction to This Text](https://www.folger.edu/explore/shakespeares-works/hamlet/an-introduction-to-this-text/) |
| Q2를 "1604/5년 2절판"이라 부름 | 팀바-B-1-draft 62 | **틀림.** Q2는 사절판(Second Quarto)이다. 2절판은 1623년 F. 연도(1604/5)는 맞음 | [UWM, The Second Quarto](https://web.uwm.edu/lib-omeka-spc2/exhibits/show/classictext/shakespeare/shakespeare1604) |
| 4.5 신사의 대사를 호레이쇼에게 주는 것이 폴리오 방식이다 | 팀가-B-1-draft 197, 팀마-B-1-draft 97 | 대체로 맞음. 폴리오 기반 현대판(Bevington, ISE)은 그 대사를 호레이쇼에게 줌. 1623년 원본 표기는 직접 보지 못함 | [ISE Hamlet Modern(F) 4.5](https://internetshakespeare.uvic.ca/doc/Ham_FM/scene/4.5/index.html) |
| 3.4 유령의 실내복은 "Q1 전통"이다(AI가 스스로 '제공 자료 아님'으로 정정) | 팀마-A-2-self_review 47·146 | 맞음. Q1(1603)에만 "Enter the ghost in his night gowne"가 있음 | [ISE Q1](https://internetshakespeare.uvic.ca/doc/Ham_Q1/scene/5/index.html), [Columbia 워크숍 초록](https://blogs.cuit.columbia.edu/medren/events/workshop-in-the-history-of-material-texts/) |
| 2626행의 결손에는 "master"/"curb" 계열 교정안이 있다 | 팀마-A-1-draft 141 | 맞음("master"가 가장 흔하고, "curb"·"lodge" 등도 제안됨) | [Standard Ebooks 주석](https://standardebooks.org/ebooks/william-shakespeare/hamlet/text/endnotes), [Yale 1917판](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AHamlet_(1917)_Yale.djvu/180) |
| 서초동은 대법원·대검찰청·서울중앙지방법원이 모인 법조 지역이다 | 팀마 여러 곳 | 대체로 맞음. 대검찰청(서초구 반포대로 157, 서초동)과 대법원의 서초동 청사(1995년 준공)를 확인함. 서울중앙지법은 '서초동 법조타운' 설명으로만 확인 | [검찰청 문서](https://thewiki.kr/w/검찰청), [문화일보](https://www.munhwa.com/article/11078830) |
| 루(운향)는 피부에 닿으면 자극·광독성 반응을 일으킬 수 있다 | 팀마-A-4-final 310, 팀마-B 여러 곳 | 맞음(식물광피부염) | [PubMed 17303046](https://pubmed.ncbi.nlm.nih.gov/17303046/), [PubMed 6617186](https://pubmed.ncbi.nlm.nih.gov/6617186/) |

## 3. 제공 텍스트 안의 사실 (원문 대조)

| 주장 | 판정 |
|---|---|
| 5막 20장, FTLN 0001–4167 | 맞음(마지막 행 FTLN 4167, 장 20개) |
| 원문 결손 두 곳: 2626 "And either … the devil", 2717 "And what's untimely done. …" | 맞음(두 행 모두 원문에 생략 부호가 있음) |
| 4.7에 "Claudio"가 나온다(3222) | 맞음 |

## 메모

- 위 표의 '나온 곳'은 그 주장이 처음 확인된 곳 위주다. 같은 주장이 다른 단계에 되풀이될 수 있다.
- 웹 출처는 2026-11-01 검색 결과다. 위키형 문서와 학습 안내는 보조 출처이므로, 보고서에 쓸 때는 원판본이나 학술판으로 다시 확인한다.
