# H7 OS · 1.2.15 OS ONLY · ARTFLIX

RESYS H7에서 자신이 가진 게임을 등록해 사용하는 한국어 Linux 커스텀 OS입니다. 첫 부팅에는 게임 추가 안내가 나타나고, 게임을 넣으면 인식된 기종별로 메뉴가 구성됩니다.

[**시험판 다운로드**](https://github.com/songjeasub-hash/H7-OS/releases/tag/v1.2.15-artflix.1) · [설치와 게임 추가](SETUP.ko.md) · [검증 결과](TESTS.ko.md) · [오류 신고](https://github.com/songjeasub-hash/H7-OS/issues/new)

![H7 ARTFLIX 시작 화면](ARTFLIX.jpg)

**H7 실기 부팅을 확인하기 전인 시험판입니다.** 기존 카드와 세이브를 보관하고 비어 있는 별도 64GB 이상 microSD 카드를 사용하세요. 이미지를 기록하면 대상 카드의 기존 내용이 모두 지워집니다.

## 다운로드와 첫 사용

1. [시험판 릴리스](https://github.com/songjeasub-hash/H7-OS/releases/tag/v1.2.15-artflix.1)의 **Assets**에서 `H7-1.2.15-OS-ONLY-ARTFLIX.zip`을 선택하세요. GitHub가 자동으로 만드는 Source code ZIP에는 OS 이미지가 들어 있지 않습니다.
2. [검증 기록](TESTS.ko.md)의 SHA-256을 확인하고 압축을 풀면 40GiB IMG 한 개가 나옵니다. 설치 전에 [SD카드 기록 방법](SETUP.ko.md)을 읽어 주세요.
3. 일반 콘솔 게임은 H7DATA의 `games`에, 아케이드 ZIP은 `roms/arcade`에 복사하세요. 게임은 직접 준비해야 합니다. 인식된 게임이 없을 때는 추가 안내만 표시됩니다.

H7 Community 부팅 로고 뒤에 ARTFLIX 시작 화면을 사용합니다. 14개 메뉴의 배경과 로고에는 fagnerpc의 ALEKFULL ARTFLIX와 Rookervik의 Carbon 테마를 사용했습니다. [테마 출처와 변경 이력](COMPONENTS.ko.md)을 참고하세요.

## 주요 기능

- 기종별 게임 목록, 포켓몬·철권 모아 보기, 파일명 기반 표지
- 게임별 저장 경로, 지원 코어의 2배속, 메뉴 복귀와 상태 기록
- PC 브라우저에서 선택한 게임을 전송하는 Wi-Fi 모드
- 읽기 전용 Linux 시스템과 별도 H7DATA 저장 영역
- 게임 ROM, 팬게임 본체, 콘솔 BIOS 모음, 개인 세이브 및 Wi-Fi 접속 설정 미포함

## 사용과 참여

[설치와 게임 추가](SETUP.ko.md)에서 SD카드 준비와 조작법을 확인하세요. [확인 범위](TESTS.ko.md)에는 PC에서 검사한 항목과 실기 확인이 남은 항목을 구분해 두었습니다.

오류를 발견하면 [Issues](https://github.com/songjeasub-hash/H7-OS/issues/new)에 재현 과정을 남겨주세요. 기기 표기, 화면 증상, SD카드 용량, 발생 단계와 재현 순서가 도움이 됩니다. 게임 파일, BIOS, 세이브, Wi-Fi 키, 전송 코드 및 개인 정보가 있는 로그는 첨부하지 마세요.

## 소스 범위와 출처

[테마 제작자와 수정 이력](THEME-CREDITS.txt) · [배포 파일 확인값](SHA256SUMS.txt)

| 경로 | 역할 |
| --- | --- |
| `cleanmenu.py` | 빈 저장소 안내, 기종별 분류와 메뉴 생성. H7 런타임의 catalog.py 및 art11.py가 필요합니다. |
| `verify_release.py` | 시험판 ZIP 또는 IMG의 크기와 SHA-256을 읽기 전용으로 확인합니다. |
| `freshfat.py` · `sfs.py` | 새 FAT32 및 SquashFS 파일시스템을 구성하는 보조 모듈입니다. |

여기에는 OS 전체를 재현하는 빌드 환경이나 모든 구성 요소의 소스가 들어 있지 않습니다. 외부 구성 요소는 [출처와 배포 점검 항목](COMPONENTS.ko.md)을 참고하세요.
