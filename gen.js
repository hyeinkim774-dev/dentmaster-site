/* 덴트마스터 홈페이지 페이지 틀.
   data/site.json(내용)으로 index.html · cases.html · stores/*.html 을 만든다.
   관리자 페이지(admin.html)가 저장할 때 이 틀로 페이지를 다시 만들어 올린다. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.DMGen = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  var LOGO = "<svg width=\"0\" height=\"0\" style=\"position:absolute\" aria-hidden=\"true\"><symbol id=\"logo\" viewBox=\"0 0 1333 278\"><path fill=\"currentColor\" fill-rule=\"evenodd\" d=\"M427 277C427 277 427 276 427 269C427 265 427 257 427 251C428 246 428 236 429 230C429 224 429 215 429 210C430 204 430 197 430 195C430 192 431 189 431 189C431 189 432 189 433 188C437 188 440 186 441 184C441 182 442 175 442 171C442 168 441 166 438 165C438 165 437 164 437 164C436 163 437 130 437 128C438 127 438 127 441 126C446 126 452 125 452 124C452 124 453 123 453 118C454 117 454 114 455 113C455 111 455 110 455 109C455 107 454 107 474 107C488 107 492 107 493 107C493 106 493 100 492 96C492 91 491 88 490 84C488 80 488 79 489 80C491 82 496 91 499 97C500 99 501 100 501 101C501 101 503 103 504 105C505 107 506 109 507 110C507 110 508 110 509 110C510 110 514 110 518 110C522 110 526 110 527 109C527 109 528 109 528 108C529 105 529 104 530 104C532 104 532 103 532 99C532 94 532 94 530 91C528 89 528 88 528 86C527 82 528 81 530 78C532 75 532 74 533 75C534 75 534 75 534 79C534 82 534 84 534 84C534 84 536 85 538 85C543 85 543 85 543 79C543 75 543 75 543 75C544 74 545 75 547 78C548 81 549 82 549 84C549 88 549 88 546 91C545 92 544 94 544 95C544 95 544 99 544 102L544 108 545 110C547 112 548 114 548 119C548 123 547 127 546 130C545 131 545 131 545 131C545 132 546 132 546 132C560 138 576 145 581 147C582 147 584 147 584 147C585 147 587 144 591 138C594 133 599 125 602 120C605 116 610 108 613 104C623 88 624 87 626 84C632 78 637 73 640 72C641 71 644 71 646 71C647 72 647 72 636 90C634 93 631 97 629 100C627 102 622 111 617 118C612 126 607 133 607 134C606 136 603 140 601 143C598 146 596 150 596 150C596 150 597 151 597 151C597 151 605 153 614 155C674 170 671 169 677 173C679 174 681 175 682 176C684 177 686 180 686 183C687 185 687 195 686 201L686 205 687 208C689 212 689 212 687 225C687 227 687 229 687 230C686 236 684 239 681 241C677 242 668 243 656 244C651 244 646 244 646 244C645 244 645 245 644 246C640 252 634 256 627 259C624 260 623 260 618 260C614 260 613 260 610 260C603 258 596 253 591 247L589 244 539 244C492 244 490 244 489 245C489 245 489 249 489 253C488 263 488 263 489 264C489 264 491 264 493 265L496 266 593 266L689 266 689 271C689 275 689 275 688 276C688 276 669 276 594 276L501 276 500 277L499 278 482 278C471 278 464 278 464 278C462 277 462 273 462 246C463 210 463 197 463 197C462 196 462 197 461 207C460 212 458 224 458 228C458 229 457 232 457 235C457 238 456 242 456 243C456 245 456 247 455 249C455 250 455 253 454 255C454 257 454 261 454 262C453 265 453 265 455 266C456 266 457 267 457 268C458 270 459 276 457 278C457 278 455 278 442 278L428 278 427 277ZM1302 278C1302 278 1301 275 1299 272C1298 270 1297 267 1297 266C1297 265 1296 264 1296 263C1296 263 1295 262 1295 261C1295 260 1292 253 1289 246C1284 232 1284 231 1283 230C1283 230 1264 230 1263 231C1262 231 1262 231 1262 253C1262 275 1262 276 1262 276C1261 277 1234 277 1233 276C1233 276 1233 271 1233 211L1233 145 1270 145C1306 145 1307 145 1310 146C1316 147 1320 149 1324 153C1327 156 1329 161 1330 167C1331 172 1331 204 1330 208C1329 217 1325 223 1318 227C1315 228 1315 228 1315 229C1315 230 1319 239 1322 249C1323 250 1325 257 1327 263C1330 270 1332 276 1332 276C1333 278 1333 278 1317 278C1306 278 1302 278 1302 278ZM952 277C946 275 943 274 939 270C936 267 934 264 933 258C932 256 932 254 932 245C932 236 932 234 932 233C932 233 939 233 947 233C957 233 961 233 961 234C961 234 961 237 961 240C962 247 962 248 964 249C965 250 965 250 980 250C996 250 996 250 997 249C998 249 999 248 999 247C1000 246 1000 246 1000 236C1000 227 1000 226 999 225C998 223 997 223 995 222C995 222 986 222 976 222C965 222 956 222 955 221C944 220 937 215 934 206C932 201 932 200 932 183C932 166 932 166 933 163C936 152 942 147 954 145C959 144 1005 144 1009 145C1015 146 1019 148 1022 152C1025 154 1026 157 1028 160C1029 165 1030 168 1030 177C1030 184 1030 184 1029 184C1029 184 1022 184 1014 184L1000 184 1000 180C1000 174 999 173 996 172C995 171 994 171 981 171C972 171 966 171 965 172C964 172 962 174 962 175C961 176 961 180 961 183C961 192 962 194 965 195C965 196 970 196 987 196C1011 196 1010 196 1017 199C1022 202 1026 206 1028 212C1029 217 1030 220 1030 237C1030 253 1029 256 1028 261C1026 268 1020 273 1013 276C1008 277 1007 277 980 277C958 277 955 277 952 277ZM0 276C0 276 0 262 0 211C0 175 0 146 0 146C0 145 4 145 37 145C73 145 75 145 78 146C84 147 87 149 91 153C94 155 96 159 97 164L98 166 98 210C98 253 98 253 97 256C95 267 89 273 79 275L76 276 38 276C9 277 1 276 0 276ZM104 276C104 276 104 258 104 210L104 145 148 145C173 145 193 145 193 145C193 146 193 152 193 159C193 169 193 172 193 172C192 172 179 172 164 172C142 172 135 172 135 173C134 173 134 176 134 184C134 193 134 195 135 195C135 195 138 196 163 196C184 196 191 196 191 196C192 196 192 200 192 209C192 221 192 221 191 221C191 222 181 222 163 222C136 222 135 222 135 222C134 223 134 228 134 236C134 248 134 248 135 249C136 249 138 250 164 250C180 250 193 250 193 250C193 250 193 256 193 263C193 272 193 276 193 276C192 277 105 277 104 276ZM197 276C197 276 197 146 197 146C198 145 230 145 230 146C230 146 231 148 232 150C235 156 242 171 247 184C262 219 264 223 265 223C265 224 265 221 265 185C265 155 265 146 266 146C266 145 270 145 280 145C294 145 295 145 295 146C295 146 295 167 295 211C295 268 295 276 295 276C294 276 288 277 278 277C264 277 263 276 262 276C262 276 260 271 257 266C253 256 246 239 239 225C231 205 228 198 228 198C227 198 227 212 227 237C227 271 227 276 226 276C226 277 198 277 197 276ZM334 276C334 276 334 264 334 225C334 179 334 174 333 173C333 173 331 173 316 173L298 173 298 172C298 172 298 165 298 158L298 145 350 145L402 145 402 159L402 173 384 173C369 173 365 173 365 173C365 174 365 188 365 224C365 269 365 275 364 276L364 277 349 277C338 277 335 276 334 276ZM701 276C701 275 701 268 701 211C701 167 701 146 701 146C701 145 702 145 719 145C729 145 737 145 737 145C737 146 740 152 749 182C752 188 755 198 757 204C761 216 762 219 762 219C763 219 763 217 766 209C768 203 773 188 778 175C782 162 786 150 787 149C787 147 788 146 788 146C788 145 792 145 806 145L824 145 824 210C824 258 824 276 824 276C823 277 796 277 795 276C795 276 795 267 795 240C795 217 795 203 795 203C794 203 794 205 792 208C792 210 789 217 787 224C785 231 780 244 777 254C774 263 771 272 770 273C770 274 769 276 769 276C768 277 757 277 756 276C755 276 755 275 750 261C742 236 732 206 731 204C731 204 731 203 730 203C730 203 730 216 730 240C730 272 730 276 729 276C729 276 727 277 715 277L702 277 701 276ZM827 276C827 276 829 266 834 244C835 240 836 238 836 235C837 233 837 232 837 230C838 229 838 227 839 226C839 225 839 223 840 222C840 220 840 219 840 217C841 216 841 213 842 211C843 209 843 205 844 203C844 201 845 199 845 198C845 197 847 189 849 181C851 172 853 164 853 164C853 163 854 161 854 159C854 157 855 155 855 155C855 154 856 152 856 150C856 149 857 147 857 146L858 145 880 145C898 145 902 145 903 146C903 146 903 147 903 149C904 150 904 152 905 153C906 160 907 166 908 170C909 171 909 174 910 175C911 181 912 184 912 185C912 186 913 192 915 198C916 205 918 211 918 212C918 213 919 215 919 216C919 218 920 219 920 220C920 220 921 222 921 224C921 226 922 228 922 229C922 229 923 231 923 232C923 233 924 235 924 236C924 237 925 240 925 241C925 243 926 246 926 248C927 250 928 253 928 254C928 255 929 260 930 265C932 270 933 275 933 276L932 276 918 276C905 277 904 276 903 276C903 275 902 273 900 265C899 257 898 255 898 254L897 254 880 254C860 254 862 253 861 257C861 258 861 259 860 260C860 261 860 263 860 265C859 266 859 268 859 269C858 270 858 272 858 273C857 274 857 275 857 276L856 277 842 277C831 277 828 276 827 276ZM1069 276C1068 276 1068 273 1068 225C1068 174 1068 174 1068 173C1067 173 1061 173 1050 173C1034 173 1033 173 1033 172C1032 171 1032 146 1033 146C1033 145 1045 145 1084 145C1113 145 1136 145 1136 145C1137 146 1137 147 1137 159C1137 169 1137 172 1136 172C1136 173 1131 173 1118 173C1104 173 1100 173 1099 173C1099 174 1099 185 1099 225C1099 264 1099 276 1099 276C1098 277 1070 277 1069 276ZM1140 276C1139 276 1139 272 1139 211C1139 157 1139 146 1140 146C1140 145 1152 145 1184 145L1228 145 1229 158C1229 167 1229 171 1228 172C1228 172 1219 172 1199 172L1170 172 1170 183C1170 191 1170 195 1170 195C1171 195 1175 196 1198 196C1214 196 1226 196 1226 196C1227 196 1227 197 1227 208C1227 218 1227 221 1227 221C1226 222 1220 222 1199 222C1177 222 1171 222 1170 222C1170 223 1170 249 1170 249C1171 249 1178 250 1199 250C1221 250 1228 250 1228 250C1229 250 1229 254 1229 263C1229 275 1229 276 1228 276C1227 277 1141 277 1140 276ZM65 250C67 249 68 248 68 246C68 245 68 233 68 210C68 176 68 175 67 174C67 173 66 172 65 172C64 171 64 171 47 171C35 171 31 171 30 172C30 172 30 181 30 211C30 232 30 250 30 250C31 250 64 250 65 250ZM623 248C625 247 626 246 629 245C637 240 642 228 639 218C639 216 638 214 637 212C636 209 635 208 633 206C628 201 624 199 618 199C609 199 601 204 597 213C596 216 595 219 595 224C595 228 596 231 598 235C600 241 605 245 612 247C615 248 620 248 623 248ZM891 224C891 224 891 222 889 215C889 214 889 212 889 211C888 207 887 204 886 202C886 201 886 199 886 197C885 196 885 193 884 191C883 184 882 183 882 181C881 176 880 174 880 175C879 175 879 178 878 183C876 191 875 195 875 197C874 198 874 200 874 201C873 203 873 206 872 208C871 211 871 214 870 215C870 217 870 219 869 220C869 223 869 224 869 224C869 225 873 225 880 225C888 225 891 225 891 224ZM1297 204C1299 203 1300 202 1301 200C1301 197 1301 177 1301 175C1300 173 1299 173 1298 172C1296 171 1295 171 1280 171C1265 171 1263 171 1263 172C1262 172 1262 174 1262 188C1262 196 1262 203 1263 203C1263 204 1263 204 1263 204C1264 204 1295 204 1297 204ZM426 184C423 184 418 183 417 183C416 182 415 180 415 176C415 174 415 168 414 162C414 156 414 147 413 141C413 134 413 131 413 129C413 127 414 125 414 123C414 116 415 104 416 100C417 89 420 81 424 75C427 71 433 66 436 66C438 66 444 70 448 74C455 81 459 89 460 99C461 102 461 102 455 102L451 102 451 103C451 105 450 108 450 111C448 117 448 120 448 120C447 120 443 121 441 121C439 121 439 121 439 120C439 119 439 118 439 116C440 114 441 110 441 107C441 105 441 105 439 105C438 104 438 105 437 109C436 115 435 119 434 124C433 133 433 132 433 150L433 167 435 168C436 168 437 169 438 169C438 170 438 173 438 178C437 183 437 183 436 184C435 184 430 185 426 184ZM574 162C575 160 575 159 574 157C574 156 573 155 572 155C571 154 553 146 550 145C549 145 549 145 549 149L549 151 547 155C546 157 544 159 544 159C544 159 543 159 543 159C543 158 543 157 543 154C543 148 543 149 538 149C534 149 534 148 534 154C534 157 534 158 533 159C532 159 532 159 530 155C528 152 528 151 528 149C527 146 528 145 530 142C531 140 532 139 532 139C532 137 531 137 527 135C519 133 519 133 509 134C497 134 497 134 497 133C497 132 496 131 495 131C495 132 494 132 494 141C494 145 494 151 494 154C493 160 493 160 494 161C494 161 497 161 501 161C505 161 512 162 517 162C525 162 550 163 562 163C564 163 567 163 569 163L572 163 574 162ZM468 118C468 117 468 114 468 113C467 113 462 113 461 113C460 114 460 117 461 118C462 118 467 118 468 118ZM489 118C490 117 490 113 489 113C489 113 488 113 486 113C482 113 482 113 482 116C482 118 482 118 486 118C488 118 489 118 489 118ZM468 102C468 102 467 101 467 100C466 91 462 81 457 74C456 73 453 71 452 69C450 67 449 66 450 66C450 66 453 67 457 69C461 71 464 72 465 73C468 74 473 74 474 73C475 72 476 72 476 72C478 73 482 81 484 87C486 92 487 101 486 102C486 102 484 102 477 102C472 102 468 102 468 102ZM458 60C454 59 450 57 446 54C444 52 443 49 441 46C440 43 439 38 439 38C440 37 443 37 452 36C455 35 459 35 462 35C464 34 468 34 471 34C474 33 477 33 479 33C485 32 484 32 484 37C484 42 483 47 482 49C479 54 473 59 467 60C465 61 461 61 458 60ZM437 33C437 32 436 28 436 24C436 16 441 9 448 5C457 1 468 0 476 4C479 5 481 7 483 11C485 16 486 18 487 18C487 19 488 19 495 19C500 19 502 19 503 20C504 20 504 21 503 23C502 26 501 26 494 27C489 28 482 28 479 29C477 29 474 29 471 30C468 30 464 30 461 31C459 31 455 31 452 32C449 32 445 32 443 33C438 33 438 33 437 33Z\"/></symbol></svg>";
  /* 메인 화면 머리말. 예전엔 미리보기용 틀이 맨 앞에 붙어 <head>가 바로 닫히는 바람에
     제목 · 설명 · 대표 주소(canonical) 같은 검색용 정보가 본문 쪽으로 밀려나 있었어요.
     지금은 다른 페이지처럼 <head> 안에 두고, 그 틀의 기본 모양(style)만 그대로 남겨요. */
  var INDEX_TOP = '<!doctype html>\n<html lang="ko" class="b-dent">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n' +
    '<style>:root{color-scheme:light;box-sizing:border-box;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}html{scroll-padding-top:env(safe-area-inset-top,0px)}body{margin:0;padding:0;font:14px -apple-system,BlinkMacSystemFont,sans-serif;background:#fff;color:#000}img{max-width:100%}[hidden]:not([hidden=until-found i]){display:none!important}</style>\n';
  var IC = { cam: "<svg class=\"ic\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z\"/><circle cx=\"12\" cy=\"13\" r=\"4\"/></svg>", menu: "<svg class=\"ic\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M3 6h18M3 12h18M3 18h18\"/></svg>", x: "<svg class=\"ic\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M18 6 6 18M6 6l12 12\"/></svg>", tel: "<svg class=\"ic\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8.1 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.5c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.8 2.2z\"/></svg>", pin: "<svg class=\"ic\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z\"/><circle cx=\"12\" cy=\"10\" r=\"3\"/></svg>" };
  var SMS_BODY = '안녕하세요, 홈페이지 보고 연락드려요.\n차종: \n다친 곳: \n(사진: 가까이 한 장, 전체 한 장)';
  var PHOTO_T = ['어느 매장으로 사진을 보낼까요?', '다친 곳 가까이 한 장, 차 전체 한 장이면 돼요.'];
  var REGION = { '서울': '서울특별시', '경기': '경기도', '인천': '인천광역시', '부산': '부산광역시', '대구': '대구광역시',
    '광주': '광주광역시', '대전': '대전광역시', '울산': '울산광역시', '세종': '세종특별자치시', '강원': '강원특별자치도',
    '충북': '충청북도', '충남': '충청남도', '전북': '전북특별자치도', '전남': '전라남도', '경북': '경상북도',
    '경남': '경상남도', '제주': '제주특별자치도' };

  /* ---------- 글자 다루기 ---------- */
  function str(s) { return s == null ? '' : String(s); }
  function esc(s) { return str(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function flat(s) { return str(s).replace(/\s*\n\s*/g, ' ').trim(); }            /* 한 줄로 */
  function lines(s) { return str(s).trim().split(/\s*\n\s*/).map(esc).join('<br>'); } /* 줄바꿈 → <br> */
  function em(s) { return esc(str(s).trim()).replace(/\*([^*]+)\*/g, '<em>$1</em>'); }   /* *강조* → <em> */
  function plain(s) { return flat(s).replace(/\*/g, ''); }
  function digits(s) { return str(s).replace(/\D/g, ''); }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function sms(mobile) { return 'sms:' + digits(mobile) + '?&body=' + encodeURIComponent(SMS_BODY); }
  function ro(word) { /* 으로 / 로 */
    var c = str(word).charCodeAt(str(word).length - 1);
    if (!(c >= 0xAC00 && c <= 0xD7A3)) return '로';
    var j = (c - 0xAC00) % 28;
    return j === 0 || j === 8 ? '로' : '으로';
  }
  function safeUrl(u) { /* http(s) 주소만 링크로 */
    u = str(u).trim();
    return /^https?:\/\//i.test(u) ? u : '';
  }
  function ldJson(o) { return JSON.stringify(o).replace(/</g, '\\u003c'); }

  /* ---------- 내용 정리 ---------- */
  function byDate(a, b) { return a.date < b.date ? 1 : a.date > b.date ? -1 : 0; }
  function prepare(data) {
    var site = data.site, stores = data.stores || [];
    var sidx = {}; stores.forEach(function (s, i) { sidx[s.id] = i; });
    var store = function (id) { return stores[sidx[id]] || { id: id, name: id }; };
    var cases = (data.cases || []).filter(function (c) { return c && c.id && sidx[c.store] !== undefined; });
    var cmap = {}; cases.forEach(function (c) { cmap[c.id] = c; });
    var allCases = cases.slice().sort(byDate);
    var posts = (data.posts || []).filter(function (p) { return p && sidx[p.store] !== undefined; })
      .map(function (p, i) { return { p: p, i: i }; })
      .sort(function (a, b) { return byDate(a.p, b.p) || sidx[a.p.store] - sidx[b.p.store] || a.i - b.i; })
      .map(function (x) { return x.p; });
    /* 차종: 사례 많은 순 → 한글 먼저 → 가나다 */
    var cnt = {}, brands = [];
    cases.forEach(function (c) { if (!(c.brand in cnt)) { cnt[c.brand] = 0; brands.push(c.brand); } cnt[c.brand]++; });
    var ko = function (b) { return /^[가-힣]/.test(b) ? 1 : 0; };
    brands.sort(function (a, b) { return cnt[b] - cnt[a] || ko(b) - ko(a) || (a < b ? -1 : a > b ? 1 : 0); });
    var pick = function (ids) { return (ids || []).map(function (id) { return cmap[id]; }).filter(Boolean); };
    var hero = cmap[data.home.heroCase] || pick(data.home.featured)[0] || allCases[0] || null;
    var h = site.hours || {};
    return { data: data, site: site, home: data.home, consult: data.consult || {}, b2b: data.b2b || {}, stores: stores, store: store,
      cases: allCases, cmap: cmap, posts: posts, brands: brands, pick: pick, hero: hero,
      hoursLine: [h.week, h.sat, h.off].filter(Boolean).join(' · '),
      hoursOpen: [h.week, h.sat].filter(Boolean).join(' · ') };
  }

  /* ---------- 조각 ---------- */
  function card(c, P, X, pre) {
    var s = X.store(c.store), url = safeUrl(c.url);
    var open = url ? '<a class="card" href="' + esc(url) + '" target="_blank" rel="noopener"' : '<div class="card"';
    return open + ' data-store="' + esc(c.store) + '" data-brand="' + esc(c.brand) + '">\n' +
      '  <div class="ph"><div><img src="' + esc(pre + c.before) + '" width="720" height="900" loading="lazy" alt="' + esc(c.alt) + ' 수리 전"><span class="tag">수리 전</span></div>' +
      '<div><img src="' + esc(pre + c.after) + '" width="720" height="900" loading="lazy" alt="' + esc(c.alt) + ' 수리 후"><span class="tag a">수리 후</span></div></div>\n' +
      '  <div class="bd"><div class="meta"><span class="st">' + esc(s.name) + '</span>' + esc(c.brand) + ' · ' + esc(c.date) + '</div>' +
      '<h3>' + esc(c.title) + '</h3><p>' + esc(c.work) + '</p></div>\n' + (url ? '</a>' : '</div>');
  }
  function cards(list, X, pre) { return list.map(function (c) { return card(c, null, X, pre); }).join(''); }
  function post(p, X, pre) {
    var url = safeUrl(p.url), s = X.store(p.store);
    var inner = '<div class="th"><img src="' + esc(pre + p.img) + '" width="640" height="480" loading="lazy" alt=""></div>' +
      '<div class="bd"><div class="meta"><span class="st">' + esc(s.name) + '</span>' + esc(p.date) + '</div><h3>' + esc(p.title) + '</h3></div>';
    return url ? '<a class="post" href="' + esc(url) + '" target="_blank" rel="noopener">' + inner + '</a>' : '<div class="post">' + inner + '</div>';
  }
  function posts(list, X, pre) { return list.map(function (p) { return post(p, X, pre); }).join(''); }
  function wm(X) { return '<svg class="lg" viewBox="0 0 1333 278" role="img" aria-label="' + esc(X.site.name) + '"><use href="#logo"/></svg><span>' + esc(X.site.areas) + '</span>'; }
  function blogLink(s) { return safeUrl(s.blog); }
  function insta(s) { var h = str(s.insta).replace(/^@/, '').trim(); return h ? 'https://www.instagram.com/' + h + '/' : ''; }


  /* ---------- 글씨 설정 (관리자 「글씨」 탭) ---------- */
  var FONTS = {
    pretendard: { name: '프리텐다드 (기본)', css: '"Pretendard Variable",Pretendard,sans-serif' },
    gmarket: { name: 'G마켓 산스 (굵은 제목용)', css: 'DMDisp,"Pretendard Variable",sans-serif' },
    noto: { name: '본고딕 (Noto Sans KR)', css: '"Noto Sans KR",sans-serif', g: 'Noto+Sans+KR:wght@400;500;700;900' },
    nanum: { name: '나눔고딕', css: '"Nanum Gothic",sans-serif', g: 'Nanum+Gothic:wght@400;700;800' },
    myeongjo: { name: '나눔명조', css: '"Nanum Myeongjo",serif', g: 'Nanum+Myeongjo:wght@400;700;800' },
    plex: { name: 'IBM Plex Sans KR', css: '"IBM Plex Sans KR",sans-serif', g: 'IBM+Plex+Sans+KR:wght@400;500;700' },
    gowun: { name: '고운돋움', css: '"Gowun Dodum",sans-serif', g: 'Gowun+Dodum' },
    blackhan: { name: '검은고딕 (강한 제목)', css: '"Black Han Sans",sans-serif', g: 'Black+Han+Sans' }
  };
  var TY_SEL = {
    title: '.dhero h1,.sub h1,main h1',
    sub: 'main .h2,main h2,.consult h2',
    card: 'main h3,main h4',
    body: 'main p,main li,main dd,.lead',
    small: '.eyebrow,.chip,main .meta,main small'
  };
  var TY_KEYS = ['titleFont', 'bodyFont', 'title', 'sub', 'card', 'body', 'small'];
  function tyMerge(st, page, dev) {
    var o = {}, a = ((st.all || {})[dev]) || {}, b = ((st[page] || {})[dev]) || {};
    TY_KEYS.forEach(function (k) { var v = b[k] != null && b[k] !== '' ? b[k] : a[k]; if (v != null && v !== '') o[k] = v; });
    return o;
  }
  function tyRules(o) {
    var r = [], px = function (v) { var n = parseFloat(v); return n >= 8 && n <= 120 ? n + 'px' : ''; };
    if (o.bodyFont && FONTS[o.bodyFont]) r.push('body,' + TY_SEL.body + '{font-family:' + FONTS[o.bodyFont].css + '!important}');
    if (o.titleFont && FONTS[o.titleFont]) r.push(TY_SEL.title + ',' + TY_SEL.sub + ',' + TY_SEL.card + '{font-family:' + FONTS[o.titleFont].css + '!important}');
    ['title', 'sub', 'card', 'body', 'small'].forEach(function (k) { var v = px(o[k]); if (v) r.push(TY_SEL[k] + '{font-size:' + v + '!important}'); });
    return r.join('');
  }
  function typo(X, page) {
    var st = (X.data && X.data.style) || {}, pc = tyMerge(st, page, 'pc'), m = tyMerge(st, page, 'm'), g = {};
    [pc.titleFont, pc.bodyFont, m.titleFont, m.bodyFont].forEach(function (f) { if (f && FONTS[f] && FONTS[f].g) g[FONTS[f].g] = 1; });
    var fam = Object.keys(g), css = '', a = tyRules(pc), b = tyRules(m);
    if (a) css += '@media(min-width:761px){' + a + '}';
    if (b) css += '@media(max-width:760px){' + b + '}';
    return (fam.length ? '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=' + fam.join('&amp;family=') + '&amp;display=swap">\n' : '') +
      (css ? '<style id="ty">' + css + '</style>\n' : '');
  }

  function head(X, o) {
    var origin = X.site.origin, P = o.P;
    return '<title>' + esc(o.title) + '</title>\n' +
      '<meta name="description" content="' + esc(o.desc) + '">\n' +
      '<link rel="canonical" href="' + esc(o.canon) + '">\n' +
      '<meta property="og:type" content="website">\n' +
      '<meta property="og:site_name" content="' + esc(X.site.name) + '">\n' +
      '<meta property="og:locale" content="ko_KR">\n' +
      '<meta property="og:title" content="' + esc(o.ogTitle || o.title) + '">\n' +
      '<meta property="og:description" content="' + esc(o.desc) + '">\n' +
      '<meta property="og:url" content="' + esc(o.canon) + '">\n' +
      '<meta property="og:image" content="' + esc(origin) + '/img/og.jpg">\n' +
      '<meta property="og:image:width" content="1200">\n' +
      '<meta property="og:image:height" content="630">\n' +
      '<meta name="twitter:card" content="summary_large_image">\n' +
      '<meta name="theme-color" content="#0B0B0C">\n' +
      '<meta name="format-detection" content="telephone=no">\n' +
      '<link rel="icon" href="' + P + 'favicon.svg" type="image/svg+xml">\n' +
      '<link rel="stylesheet" href="' + P + 'dent.css">\n' +
      '<link rel="stylesheet" href="' + P + 'brand.css">\n' + typo(X, o.page || 'index') +
      (o.ld ? '<script type="application/ld+json">' + ldJson(o.ld) + '</script>\n' : '');
  }

  function top(X, P, cur) {
    var n = esc(X.site.name);
    return LOGO + '\n' +
      '<a class="skip" href="#main">본문으로 건너뛰기</a>\n' +
      '<div class="util"><div class="wrap">' + X.stores.map(function (s) {
        return '<a href="tel:' + digits(s.tel) + '"><b>' + esc(s.name) + '</b>' + esc(s.tel) + '</a>';
      }).join('') + '<span>' + esc(X.hoursLine) + '</span></div></div>\n' +
      '<header class="hd"><div class="wrap">\n' +
      '  <a class="wm" href="' + P + 'index.html" aria-label="' + n + ' 처음 화면">' + wm(X) + '</a>\n' +
      '  <nav class="nav" aria-label="주 메뉴"><a href="' + P + 'cases.html"' + (cur === 'cases' ? ' aria-current="page"' : '') + '>수리 사례</a>' +
      '<a href="' + P + 'index.html#services">서비스</a><a href="' + P + 'index.html#stores"' + (cur === 'stores' ? ' aria-current="page"' : '') + '>매장 안내</a>' +
      '<a href="' + P + 'index.html#guides">알아두기</a><a href="' + P + 'business.html"' + (cur === 'business' ? ' aria-current="page"' : '') + '>기업 제휴</a></nav>\n' +
      '  <button class="btn y" type="button" data-open="sheet" data-mode="photo">' + IC.cam + '사진으로 상담</button>\n' +
      '  <button class="menu" type="button" data-open="mnav" aria-label="메뉴 열기">' + IC.menu + '</button>\n' +
      '</div></header>\n';
  }

  function consult(X, button) {
    return '<div class="consult"><div class="wrap">\n' +
      '  <div><h2>' + esc(X.consult.title) + '</h2><p>' + esc(X.consult.text) + '</p></div>\n' +
      '  ' + button + '\n' +
      '</div></div>\n';
  }

  function bottom(X, P, mbar) {
    var n = esc(X.site.name);
    var blogs = X.stores.filter(blogLink).map(function (s) {
      return '<li><a href="' + esc(blogLink(s)) + '" target="_blank" rel="noopener">' + esc(s.name) + ' 블로그</a></li>';
    }).join('');
    var instas = X.stores.filter(insta).map(function (s) {
      return '<li><a href="' + esc(insta(s)) + '" target="_blank" rel="noopener">' + esc(s.name) + ' 인스타그램</a></li>';
    }).join('');
    var C = X.consult || {};
    var titles = { photo: [C.photoTitle || PHOTO_T[0], C.photoText || PHOTO_T[1]], call: [C.callTitle || '어느 매장에 전화할까요?', C.callText || X.hoursLine] };
    return '<footer><div class="wrap">\n' +
      '  <div><a class="wm" href="' + P + 'index.html">' + wm(X) + '</a>\n' +
      '    <p>' + X.stores.map(function (s) {
        return n + ' ' + esc(s.name) + ' <a href="tel:' + digits(s.tel) + '">' + esc(s.tel) + '</a>';
      }).join('<br>') + '</p></div>\n' +
      '  <div><h5>매장</h5><ul>' + X.stores.map(function (s) {
        return '<li><a href="' + P + 'stores/' + esc(s.id) + '.html">' + n + ' ' + esc(s.name) + '</a></li>';
      }).join('') + '</ul></div>\n' +
      '  <div><h5>안내</h5><ul><li><a href="' + P + 'cases.html">수리 사례</a></li><li><a href="' + P + 'business.html">기업 제휴</a></li></ul></div>\n' +
      '  <div><h5>블로그 · 인스타그램</h5><ul>' + blogs + instas + '</ul></div>\n' +
      '</div><div class="wrap f-bt">© ' + esc(X.site.year) + ' ' + n + '</div></footer>\n' +
      '<div class="sheet" id="sheet" hidden role="dialog" aria-modal="true" aria-labelledby="sheet-t" data-mode="photo" data-titles="' + esc(JSON.stringify(titles)) + '">\n' +
      '  <div class="sheet-bg" data-close></div>\n' +
      '  <div class="sheet-panel">\n' +
      '    <div class="sheet-hd"><div><h2 id="sheet-t">' + esc(titles.photo[0]) + '</h2><p id="sheet-d">' + esc(titles.photo[1]) + '</p></div>' +
      '<button class="x" type="button" data-close aria-label="닫기">' + IC.x + '</button></div>\n' +
      '    <ul>' + X.stores.map(function (s) {
        return '<li><div class="nm"><b>' + n + ' ' + esc(s.name) + '</b><span>전화 ' + esc(s.tel) + ' · 휴대폰 ' + esc(s.mobile) + '</span></div>' +
          '<div class="sa"><a class="c" href="tel:' + digits(s.tel) + '">' + IC.tel + '전화</a>' +
          '<a class="p" href="' + sms(s.mobile) + '">' + IC.cam + '문자로 사진</a></div></li>';
      }).join('') + '</ul>\n' +
      '  </div>\n' +
      '</div>\n' +
      '<div class="mnav" id="mnav" hidden role="dialog" aria-modal="true" aria-label="메뉴">\n' +
      '  <div class="mhd"><a class="wm" href="' + P + 'index.html">' + wm(X) + '</a><button class="x" type="button" data-close aria-label="메뉴 닫기">' + IC.x + '</button></div>\n' +
      '  <nav><a href="' + P + 'cases.html">수리 사례</a><a href="' + P + 'index.html#services">서비스</a><a href="' + P + 'index.html#stores">매장 안내</a><a href="' + P + 'index.html#guides">알아두기</a><a href="' + P + 'business.html">기업 제휴</a></nav>\n' +
      '  <h6>매장</h6>\n' +
      '  <div class="mst">' + X.stores.map(function (s) {
        return '<a href="' + P + 'stores/' + esc(s.id) + '.html">' + esc(s.name) + '<small>' + esc(s.near) + '</small></a>';
      }).join('') + '</div>\n' +
      '  <button class="btn pri" type="button" data-open="sheet" data-mode="photo">' + IC.cam + '사진으로 상담</button>\n' +
      '</div>\n' +
      '<div class="mbar">' + mbar + '</div>\n' +
      '<script src="' + P + 'site.js"></script>\n';
  }

  var MBAR_SHEET = '<button type="button" data-open="sheet" data-mode="call">__TEL__전화</button><button class="k" type="button" data-open="sheet" data-mode="photo">__CAM__사진으로 상담</button>';
  function mbarSheet() { return MBAR_SHEET.replace('__TEL__', IC.tel).replace('__CAM__', IC.cam); }
  var CONSULT_SHEET = '<button class="btn" type="button" data-open="sheet" data-mode="photo">가까운 매장 고르고 보내기 →</button>';
  var DOC_TOP = '<!doctype html>\n<html lang="ko" class="b-dent">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n';

  function blinks(X) {
    return X.stores.filter(blogLink).map(function (s) {
      return '<a href="' + esc(blogLink(s)) + '" target="_blank" rel="noopener">' + esc(s.name) + ' 블로그 ↗</a>';
    }).join('');
  }

  /* ---------- 처음 화면 ---------- */
  function pageIndex(X) {
    var site = X.site, home = X.home, hc = X.hero, n = esc(site.name), o = site.origin;
    var ld = { '@context': 'https://schema.org', '@type': 'Organization', name: site.name, url: o,
      subOrganization: X.stores.map(function (s) {
        return { '@type': 'AutoRepair', name: site.name + ' ' + s.name, url: o + '/stores/' + s.id, telephone: s.tel };
      }) };
    var hero = '';
    if (hc) {
      var hs = X.store(hc.store), hurl = safeUrl(hc.url);
      hero = '<section class="ba-sec"><div class="wrap ba-grid">\n' +
        '  <div class="ba-txt">\n' +
        '    <span class="eyebrow">수리 전 · 후</span>\n' +
        '    <h2 class="h2">' + esc(home.heroText) + '</h2>\n' +
        '    <p class="ba-cap">' + (hurl ? '<a href="' + esc(hurl) + '" target="_blank" rel="noopener">' : '<span>') +
        '<b>' + esc(home.heroModel) + '</b>' + (hurl ? '</a>' : '</span>') +
        '<a class="st" href="stores/' + esc(hs.id) + '.html">' + n + ' ' + esc(hs.name) + ' →</a></p>\n' +
        '    <p class="ba-hint">가운데 막대를 좌우로 밀어 보세요</p>\n' +
        '  </div>\n' +
        '  <div class="ba">\n' +
        '    <img src="' + esc(hc.after) + '" width="720" height="900" alt="' + esc(hc.alt) + ' 수리 후">\n' +
        '    <div class="ba-b"><img src="' + esc(hc.before) + '" width="720" height="900" alt="' + esc(hc.alt) + ' 수리 전"></div>\n' +
        '    <span class="ba-line" aria-hidden="true"></span>\n' +
        '    <span class="t b">수리 전</span><span class="t a">수리 후</span>\n' +
        '    <input type="range" min="0" max="100" value="50" aria-label="수리 전후 비교 — 좌우로 밀어 보기">\n' +
        '  </div>\n' +
        '</div></section>\n\n';
    }
    return INDEX_TOP +
      head(X, { P: '', title: site.title, ogTitle: home.ogTitle, desc: home.description, canon: o + '/', ld: ld }) +
      '</head>\n<body>\n' + top(X, '', '') +
      '<main id="main">\n\n' +
      '<section class="dhero">\n' +
      '  <picture class="dh-bg"><source media="(max-width:760px)" srcset="img/hero-m.jpg"><img src="img/hero.jpg" width="1464" height="823" alt="어두운 차고 안 노란 스포츠카의 옆모습"></picture>\n' +
      '  <div class="wrap dh-in">\n' +
      '    <span class="eyebrow">' + esc(home.eyebrow) + '</span>\n' +
      '    <h1>' + lines(home.title) + '</h1>\n' +
      '    <p>' + lines(home.lead) + '</p>\n' +
      '    <div class="cta"><button class="btn y" type="button" data-open="sheet" data-mode="photo">사진 두 장으로 상담하기 →</button><a class="btn ghost" href="#stores">가까운 매장 찾기</a></div>\n' +
      '  </div>\n' +
      '</section>\n\n' +
      hero +
      '<nav class="sstrip" aria-label="매장"><div class="wrap">' + X.stores.map(function (s, i) {
        return '<a href="stores/' + esc(s.id) + '.html"><i>' + pad2(i + 1) + '</i><span><b>' + esc(s.name) + '</b><small>' + esc(s.near) + '<br>' + esc(s.tel) + '</small></span><em aria-hidden="true">→</em></a>';
      }).join('') + '</div></nav>\n\n' +
      '<section id="blog"><div class="wrap">\n' +
      '  <div class="cars"><em>차종으로 찾기</em>' + X.brands.map(function (b) {
        return '<a href="cases.html?brand=' + encodeURIComponent(b) + '">' + esc(b) + '</a>';
      }).join('') + '</div>\n' +
      '  <span class="eyebrow">블로그</span><h2 class="h2">블로그 새 글</h2><p class="lead">' + esc(home.blogLead) + '</p>\n' +
      '  <div class="posts">' + posts(X.posts.slice(0, 8), X, '') + '</div>\n' +
      '  <div class="blinks">' + blinks(X) + '</div>\n' +
      '</div></section>\n\n' +
      '<section id="services" class="sec-y"><div class="wrap">\n' +
      '  <span class="eyebrow">서비스</span><h2 class="h2">무엇을 하나요</h2>\n' +
      '  <div class="svc-list">' + (X.data.services || []).map(function (v, i) {
        return '<div class="svc-row"><i>' + pad2(i + 1) + '</i><h3>' + esc(v.title) + '</h3><p>' + esc(v.text) + '</p></div>';
      }).join('') + '</div>\n' +
      '</div></section>\n\n' +
      '<section id="stores" class="sec-w"><div class="wrap">\n' +
      '  <span class="eyebrow">매장 안내</span><h2 class="h2">가까운 매장</h2>\n' +
      '  <div class="srows">' + X.stores.map(function (s) {
        var t = digits(s.tel), h = site.hours || {};
        return '<div class="srow">\n' +
          '  <div class="sn"><small>' + n + '</small><h3><a href="stores/' + esc(s.id) + '.html">' + esc(s.name) + '</a></h3><span class="near">' + esc(s.near) + '</span></div>\n' +
          '  <div class="si"><span>주소</span>' + lines(s.address) + '</div>\n' +
          '  <div class="si"><span>전화 · 휴대폰</span><a href="tel:' + t + '">' + esc(s.tel) + '</a><br><a href="tel:' + digits(s.mobile) + '">' + esc(s.mobile) + '</a></div>\n' +
          '  <div class="si"><span>영업시간</span>' + [h.week, h.sat, h.off].filter(Boolean).map(esc).join('<br>') + '</div>\n' +
          '  <div class="sa"><a href="tel:' + t + '">전화</a><a href="https://map.naver.com/p/entry/place/' + esc(s.place) + '" target="_blank" rel="noopener">길찾기</a>' +
          '<a class="k" href="https://m.place.naver.com/place/' + esc(s.place) + '/review/visitor" target="_blank" rel="noopener">리뷰</a></div>\n' +
          '</div>';
      }).join('') + '</div>\n' +
      '</div></section>\n\n' +
      '<section id="cases" class="sec-k"><div class="wrap">\n' +
      '  <div class="sec-head">\n' +
      '    <div><span class="eyebrow">수리 사례</span><h2 class="h2">대표 수리 사례</h2><p class="lead">' + esc(home.casesLead) + '</p></div>\n' +
      '    <a class="btn line" href="cases.html">사례 전체 보기 →</a>\n' +
      '  </div>\n' +
      '  <div class="grid">' + cards(X.pick(home.featured), X, '') + '</div>\n' +
      '  <div class="more m-only"><a class="btn line" href="cases.html">사례 전체 보기 →</a></div>\n' +
      '</div></section>\n\n' +
      '<section class="guides" id="guides"><div class="wrap">\n' +
      '  <span class="eyebrow">알아두기</span><h2 class="h2">고치기 전에 알아두기</h2>\n' +
      '  <div class="g-grid">' + (X.data.guides || []).map(function (g) {
        var u = safeUrl(g.url);
        var inner = '<i>' + esc(g.tag) + '</i><h3>' + esc(g.title) + '</h3><p>' + esc(g.text) + '</p>';
        return u ? '<a class="g" href="' + esc(u) + '" target="_blank" rel="noopener">' + inner + '<span class="go">블로그에서 읽기 ↗</span></a>'
          : '<div class="g">' + inner + '</div>';
      }).join('') + '</div>\n' +
      '</div></section>\n\n' +
      (X.b2b.title ? '<section class="b2b-band"><div class="wrap">\n' +
      '  <div><span class="eyebrow">기업 제휴</span><h2 class="h2">' + lines(X.b2b.title) + '</h2><p class="lead">' + esc(X.b2b.lead) + '</p></div>\n' +
      '  <div>' + who(X) + '<a class="btn line" href="business.html">기업 제휴 안내 →</a></div>\n' +
      '</div></section>\n\n' : '') +
      consult(X, CONSULT_SHEET) +
      '</main>\n' +
      bottom(X, '', mbarSheet()) +
      '\n</body></html>';
  }

  /* ---------- 수리 사례 ---------- */
  function pageCases(X) {
    var site = X.site, o = site.origin, n = site.name;
    var title = String(site.areas).replace(/ · /g, '·') + ' 덴트·판금도색 수리 전후 사례 | ' + n;
    var desc = n + ' ' + site.areas + ' 매장의 실제 수리 전후 사진. 문콕 · 찌그러짐 · 긁힘 복원 사례를 매장과 차종으로 골라 볼 수 있어요.';
    var has = {}; X.cases.forEach(function (c) { has[c.store] = 1; });
    var fallback = X.stores.filter(function (s) { return !has[s.id]; }).map(function (s) {
      var b = blogLink(s);
      return '  <div data-for="' + esc(s.id) + '" hidden><p class="lead" style="margin-top:30px">' + esc(s.name) + ' 사례는 블로그 새 글로 보여 드려요.</p>' +
        '<div class="posts">' + posts(X.posts.filter(function (p) { return p.store === s.id; }).slice(0, 8), X, '') + '</div>' +
        (b ? '<div class="more"><a class="btn line" href="' + esc(b) + '" target="_blank" rel="noopener">' + esc(s.name) + ' 블로그에서 더 보기 ↗</a></div>' : '') +
        '</div>\n';
    }).join('');
    return DOC_TOP + head(X, { P: '', title: title, desc: desc, canon: o + '/cases', page: 'cases' }) +
      '</head>\n<body>\n' + top(X, '', 'cases') +
      '<main id="main">\n\n' +
      '<div class="sub"><div class="wrap">\n' +
      '  <div class="eyebrow">수리 사례</div><h1>수리 사례</h1>\n' +
      '  <p>매장 블로그에 올린 수리 전후 사진이에요.<br>사진을 누르면 블로그 글로 이어져요.</p>\n' +
      '</div></div>\n' +
      '<section class="tight"><div class="wrap">\n' +
      '  <div class="frow"><em>매장</em><div class="filters" role="group" aria-label="매장"><button type="button" data-f="store" data-v="" aria-pressed="true" class="on">전체</button>' +
      X.stores.map(function (s) { return '<button type="button" data-f="store" data-v="' + esc(s.id) + '" aria-pressed="false">' + esc(s.name) + '</button>'; }).join('') + '</div></div>\n' +
      '  <div class="frow"><em>차종</em><div class="filters" role="group" aria-label="차종"><button type="button" data-f="brand" data-v="" aria-pressed="true" class="on">전체</button>' +
      X.brands.map(function (b) { return '<button type="button" data-f="brand" data-v="' + esc(b) + '" aria-pressed="false">' + esc(b) + '</button>'; }).join('') + '</div></div>\n' +
      '  <div class="grid" id="case-list">' + cards(X.cases, X, '') + '</div>\n' +
      '  <div class="empty" id="case-empty" hidden><b>이 조건의 사례는 아직 정리 중이에요</b><p>매장 블로그에서 더 많은 수리 기록을 볼 수 있어요.</p></div>\n' +
      fallback +
      '  <h2 class="h2" style="font-size:22px;margin-top:64px">블로그에서 더 보기</h2>\n' +
      '  <div class="blinks">' + blinks(X) + '</div>\n' +
      '</div></section>\n' +
      consult(X, CONSULT_SHEET) +
      '</main>\n' +
      bottom(X, '', mbarSheet()) +
      '</body>\n</html>\n';
  }

  /* ---------- 매장 ---------- */
  function hoursSpec(h) {
    var out = [];
    var rng = function (t) {
      var m = /(\d{1,2})(?::(\d{2}))?\s*[–~\-]\s*(\d{1,2})(?::(\d{2}))?/.exec(str(t));
      return m ? [pad2(+m[1]) + ':' + (m[2] || '00'), pad2(+m[3]) + ':' + (m[4] || '00')] : null;
    };
    var w = rng(h.week), s = rng(h.sat);
    if (w) out.push({ '@type': 'OpeningHoursSpecification', dayOfWeek: ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'], opens: w[0], closes: w[1] });
    if (s) out.push({ '@type': 'OpeningHoursSpecification', dayOfWeek: 'Saturday', opens: s[0], closes: s[1] });
    return out;
  }
  function postal(address) {
    var t = flat(address).split(' ').filter(Boolean), region = '', loc = [];
    if (t.length > 1 && (REGION[t[0]] || /(특별시|광역시|특별자치시|특별자치도|도)$/.test(t[0]))) { var r = t.shift(); region = REGION[r] || r; }
    while (t.length > 1 && /(시|군|구)$/.test(t[0])) loc.push(t.shift());
    return { '@type': 'PostalAddress', streetAddress: t.join(' '), addressLocality: loc.join(' '), addressRegion: region, addressCountry: 'KR' };
  }
  function pageStore(X, s) {
    var site = X.site, o = site.origin, n = site.name, h = site.hours || {};
    var full = n + ' ' + s.name, t = digits(s.tel), m = sms(s.mobile), b = blogLink(s), ig = insta(s);
    var title = s.pageTitle || full + ' — ' + (s.seo ? s.seo + ' ' : '') + '덴트 · 판금도색';
    var desc = full + '. ' + plain(s.headline) + '. ' + flat(s.address) + ' · ' + s.tel + ' · ' + s.mobile + (X.hoursOpen ? ' · ' + X.hoursOpen : '') + '. 사진으로 먼저 상담하세요.';
    var same = ['https://m.place.naver.com/place/' + s.place + '/home'];
    if (b) same.push(b);
    if (ig) same.push(ig);
    var ld = { '@context': 'https://schema.org', '@type': 'AutoRepair', name: full, url: o + '/stores/' + s.id, telephone: s.tel,
      image: o + '/img/og.jpg', address: postal(s.address) };
    var spec = hoursSpec(h);
    if (spec.length) ld.openingHoursSpecification = spec;
    ld.sameAs = same;
    ld.parentOrganization = { '@type': 'Organization', name: n, url: o };
    if (s.about) ld.description = flat(s.about);
    /* 매장 소개 · 자주 묻는 질문 · 주차: site.json 매장 항목에 about · faq · parking 이 있을 때만 보여요 */
    var aboutSec = s.about ? '<section class="about-s"><div class="wrap">\n' +
      '  <div class="eyebrow">매장 소개</div><h2 class="h2">' + esc(full) + ' 소개</h2>\n' +
      '  <p class="lead">' + esc(flat(s.about)) + '</p>\n' +
      '</div></section>\n\n' : '';
    var faqs = (s.faq || []).filter(function (f) { return f && f.q && f.a; });
    var faqSec = faqs.length ? '<section class="faq-s"><div class="wrap">\n' +
      '  <div class="eyebrow">자주 묻는 질문</div><h2 class="h2">' + esc(s.name) + ' 자주 묻는 질문</h2>\n' +
      '  <dl class="faq">' + faqs.map(function (f) { return '<dt>' + esc(f.q) + '</dt><dd>' + esc(f.a) + '</dd>'; }).join('') + '</dl>\n' +
      '</div></section>\n\n' : '';
    var mine = X.pick(s.cases).filter(function (c) { return c.store === s.id; });
    /* 위 수리 사례 카드로 이미 보여 준 블로그 글은 아래 블로그 목록에서 빼요(같은 글이 두 번 안 보이게) */
    var shown = {}; mine.forEach(function (c) { var m = /\/(\d{9,})/.exec(str(c.url)); if (m) shown[m[1]] = 1; });
    var casesSec = mine.length ? '<section style="padding-top:24px"><div class="wrap">\n' +
      '  <div class="sec-head"><div><div class="eyebrow">수리 사례</div><h2 class="h2">' + esc(s.name) + ' 수리 사례</h2></div><a class="btn line" href="../cases.html?store=' + esc(s.id) + '">사례 더 보기 →</a></div>\n' +
      '  <div class="grid">' + cards(mine, X, '../') + '</div>\n' +
      '  <div class="more m-only"><a class="btn line" href="../cases.html?store=' + esc(s.id) + '">사례 더 보기 →</a></div>\n' +
      '</div></section>\n' : '';
    var others = X.stores.filter(function (x) { return x.id !== s.id; });
    var blogBtn = b ? '<a class="btn line" href="' + esc(b) + '" target="_blank" rel="noopener">블로그 전체 보기 ↗</a>' : '';
    return DOC_TOP + head(X, { P: '../', title: title, desc: desc, canon: o + '/stores/' + s.id, ld: ld, page: 'stores' }) +
      '</head>\n<body>\n' + top(X, '../', 'stores') +
      '<main id="main">\n\n' +
      '<div class="sub"><div class="wrap">\n' +
      '  <span class="chip">' + esc(n) + '</span>\n' +
      '  <h1>' + esc(full) + '</h1>\n' +
      '  <p class="hl">' + em(s.headline) + '</p><p class="hs">' + esc(s.intro) + '</p>\n' +
      '  <p>' + esc(s.address) + '<br>전화 ' + esc(s.tel) + ' · 휴대폰 ' + esc(s.mobile) + '</p>\n' +
      '  <div class="cta"><a class="btn pri" href="tel:' + t + '">' + IC.tel + esc(s.tel) + '</a><a class="btn ghost" href="' + m + '">' + IC.cam + '문자로 사진</a>' +
      '<a class="btn ghost" href="https://map.naver.com/p/entry/place/' + esc(s.place) + '" target="_blank" rel="noopener">' + IC.pin + '길찾기</a></div>\n' +
      '</div></div>\n\n' + aboutSec +
      '<section class="tight"><div class="wrap info">\n' +
      '  <div class="box"><h2>매장 정보</h2>\n' +
      '    <dl class="dl">\n' +
      '      <dt>주소</dt><dd>' + esc(s.address) + '</dd>\n' +
      '      <dt>전화</dt><dd><a href="tel:' + t + '">' + esc(s.tel) + '</a></dd>\n' +
      '      <dt>휴대폰</dt><dd><a href="tel:' + digits(s.mobile) + '">' + esc(s.mobile) + '</a> · <a class="sms" href="' + m + '">문자로 사진 상담</a></dd>\n' +
      '      <dt>영업시간</dt><dd>' + esc(X.hoursOpen) + '</dd>\n' +
      '      <dt>휴무</dt><dd>' + esc(h.off) + '</dd>\n' +
      (s.parking ? '      <dt>주차</dt><dd>' + esc(s.parking) + '</dd>\n' : '      \n') +
      '    </dl>\n' +
      '  </div>\n' +
      '  <div class="box"><h2>바로가기</h2>\n' +
      '    <ul class="links">\n' +
      '      \n' +
      '      <li><a href="https://m.place.naver.com/place/' + esc(s.place) + '/home" target="_blank" rel="noopener">네이버 플레이스<small>위치 · 사진</small></a></li>\n' +
      '      <li><a href="https://m.place.naver.com/place/' + esc(s.place) + '/review/visitor" target="_blank" rel="noopener">방문자 리뷰<small>네이버</small></a></li>\n' +
      (b ? '      <li><a href="' + esc(b) + '" target="_blank" rel="noopener">블로그<small>수리 기록</small></a></li>\n' : '') +
      '      ' + (ig ? '<li><a href="' + esc(ig) + '" target="_blank" rel="noopener">인스타그램<small>@' + esc(str(s.insta).replace(/^@/, '')) + '</small></a></li>' : '') + '\n' +
      '    </ul>\n' +
      '  </div>\n' +
      '</div></section>\n\n' +
      casesSec + '\n' +
      '<section class="blog"><div class="wrap">\n' +
      '  <div class="sec-head"><div><div class="eyebrow">블로그</div><h2 class="h2">' + esc(s.name) + (mine.length ? ' 최근 수리 기록' : ' 최근 수리 사례') + '</h2></div>' + blogBtn + '</div>\n' +
      '  <div class="posts">' + posts(X.posts.filter(function (p) { return p.store === s.id && !shown[p.id]; }).slice(0, 8), X, '../') + '</div>\n' +
      (blogBtn ? '  <div class="more m-only">' + blogBtn + '</div>\n' : '') +
      '</div></section>\n\n' +
      '<section><div class="wrap">\n' +
      '  <div class="eyebrow">매장 안내</div><h2 class="h2">다른 매장</h2>\n' +
      '  <div class="others' + (others.length <= 2 ? ' two' : '') + '">' + others.map(function (x) {
        return '<a href="' + esc(x.id) + '.html"><small>' + esc(n) + '</small><b>' + esc(x.name) + '</b><span>' + esc(x.near) + '</span></a>';
      }).join('') + '</div>\n' +
      '</div></section>\n\n' + faqSec +
      consult(X, '<a class="btn" href="' + m + '">' + esc(s.name) + ro(s.name) + ' 사진 보내기 →</a>') +
      '</main>\n' +
      bottom(X, '../', '<a href="tel:' + t + '">' + IC.tel + '전화</a><a class="k" href="' + m + '">' + IC.cam + '문자로 사진 보내기</a>') +
      '</body>\n</html>\n';
  }

  /* ---------- 기업 제휴 ---------- */
  function who(X) { return '<div class="who">' + (X.b2b.who || []).map(function (w) { return '<span>' + esc(w) + '</span>'; }).join('') + '</div>'; }
  function pageBusiness(X) {
    var site = X.site, o = site.origin, n = site.name, B = X.b2b;
    return DOC_TOP + head(X, { P: '', title: '법인·렌터카 차량 덴트·판금도색 제휴 | ' + n, desc: plain(B.pageDescription), canon: o + '/business', page: 'business' }) +
      '</head>\n<body>\n' + top(X, '', 'business') +
      '<main id="main">\n\n' +
      '<div class="sub biz"><picture class="biz-bg"><source media="(max-width:760px)" srcset="img/b2b-m.jpg"><img src="img/b2b.jpg" alt="여러 대의 수입차가 전시된 매장" width="1269" height="713" fetchpriority="high"></picture><div class="wrap">\n' +
      '  <div class="eyebrow">기업 제휴</div><h1>' + lines(B.title) + '</h1>\n' +
      '  <p>' + lines(B.pageLead) + '</p>\n' +
      '  <div class="cta"><button class="btn y" type="button" data-open="sheet" data-mode="call">' + IC.tel + esc(B.callBtn || '매장에 전화로 문의') + '</button><button class="btn ghost" type="button" data-open="sheet" data-mode="photo">' + IC.cam + esc(B.photoBtn || '사진 먼저 보내기') + '</button></div>\n' +
      '</div></div>\n\n' +
      '<section><div class="wrap">\n' +
      '  <span class="eyebrow">대상</span><h2 class="h2">이런 곳이라면 편해져요</h2>\n' +
      '  ' + who(X) + '\n' +
      '  <div class="pts">' + (B.points || []).map(function (v, i) {
        return '<div class="pt"><i>' + pad2(i + 1) + '</i><h3>' + esc(v.title) + '</h3><p>' + esc(v.text) + '</p></div>';
      }).join('') + '</div>\n' +
      '</div></section>\n\n' +
      '<section><div class="wrap">\n' +
      '  <span class="eyebrow">진행 순서</span><h2 class="h2">이렇게 진행해요</h2><p class="lead">' + esc(B.processLead) + '</p>\n' +
      '  <ol class="steps">' + (B.steps || []).map(function (v, i) {
        return '<li><b>' + (i + 1) + '</b><div><h4>' + esc(v.title) + '</h4><p>' + esc(v.text) + '</p></div></li>';
      }).join('') + '</ol>\n' +
      '</div></section>\n\n' +
      '<section><div class="wrap ask">\n' +
      '  <div><span class="eyebrow">문의</span><h2 class="h2">문의할 때 알려 주세요</h2>\n' +
      '    <ol class="asklist">' + (B.ask || []).map(function (a) { return '<li>' + esc(a) + '</li>'; }).join('') + '</ol></div>\n' +
      '  <div class="contact">' + X.stores.map(function (s) {
        return '<div class="ct"><b>' + esc(n) + ' ' + esc(s.name) + '</b><small>' + esc(s.near) + '</small>' +
          '<a href="tel:' + digits(s.tel) + '">' + IC.tel + esc(s.tel) + '</a>' +
          '<a href="' + sms(s.mobile) + '">' + IC.cam + esc(s.mobile) + ' · 문자로 사진</a></div>';
      }).join('') + '</div>\n' +
      '</div></section>\n' +
      '</main>\n' +
      bottom(X, '', mbarSheet()) +
      '</body>\n</html>\n';
  }

  /* ---------- 전체 ---------- */
  function build(data) {
    var X = prepare(data), out = {};
    out['index.html'] = pageIndex(X);
    out['cases.html'] = pageCases(X);
    if (X.b2b.title) out['business.html'] = pageBusiness(X);
    X.stores.forEach(function (s) { out['stores/' + s.id + '.html'] = pageStore(X, s); });
    Object.keys(out).forEach(function (k) { out[k] = brMarks(out[k]); });
    return out;
  }

  /* 모바일에서만 · PC에서만 줄바꿈: 글 속 {m} · {pc} 표시를 바꿔요 */
  var BR_RE = /[ \t]*\{(m|pc)\}[ \t]*/g;
  function brMarks(html) {
    var strip = function (t) { return t.replace(BR_RE, ' '); };
    html = html.replace(/<title>[\s\S]*?<\/title>|<script[\s\S]*?<\/script>|="[^"]*"/g, strip);
    return html.replace(BR_RE, function (m0, k) { return '<span class="sp-' + k + '"> </span><br class="br-' + k + '">'; });
  }

  /* 관리자가 저장 전에 확인하는 것들 */
  function check(data) {
    var errs = [], warn = [];
    var ids = {};
    (data.stores || []).forEach(function (s) {
      if (!/^[a-z0-9-]+$/.test(s.id || '')) errs.push('매장 주소 이름(' + s.id + ')은 영문 소문자·숫자만 돼요');
      if (ids[s.id]) errs.push('매장 이름이 겹쳐요: ' + s.id); ids[s.id] = 1;
      if (!s.name) errs.push('매장 이름이 비어 있어요');
      if (!digits(s.tel)) errs.push(s.name + ' 전화번호가 비어 있어요');
      if (!digits(s.mobile)) errs.push(s.name + ' 휴대폰 번호가 비어 있어요');
      if (!digits(s.place)) warn.push(s.name + ' 네이버 플레이스 번호가 비어 있어서 길찾기 · 리뷰 버튼이 안 열려요');
    });
    var cids = {};
    (data.cases || []).forEach(function (c) {
      var label = c.title || c.id;
      if (cids[c.id]) errs.push('사례 번호가 겹쳐요: ' + c.id); cids[c.id] = 1;
      if (!c.before || !c.after) errs.push('사진이 빠진 사례: ' + label);
      if (!c.title) errs.push('제목이 빠진 사례가 있어요');
      if (!/^\d{4}\.\d{2}\.\d{2}$/.test(c.date || '')) errs.push('날짜를 확인해 주세요: ' + label);
      if (!ids[c.store]) errs.push('매장이 없는 사례: ' + label);
      if (c.url && !safeUrl(c.url)) errs.push('블로그 주소는 https:// 로 시작해야 해요: ' + label);
    });
    var pids = {};
    (data.posts || []).forEach(function (p) {
      var label = p.title || p.url;
      if (pids[p.id]) errs.push('같은 블로그 글이 두 번 들어가 있어요: ' + label); pids[p.id] = 1;
      if (!p.img) errs.push('사진이 빠진 블로그 글: ' + label);
      if (!p.title) errs.push('제목이 빠진 블로그 글이 있어요');
      if (!/^\d{4}\.\d{2}\.\d{2}$/.test(p.date || '')) errs.push('날짜를 확인해 주세요: ' + label);
      if (!safeUrl(p.url)) errs.push('글 주소는 https:// 로 시작해야 해요: ' + label);
    });
    (data.guides || []).forEach(function (g) { if (g.url && !safeUrl(g.url)) errs.push('알아두기 링크는 https:// 로 시작해야 해요: ' + (g.title || '')); });
    var f = (data.home.featured || []).filter(function (id) { return cids[id]; }).length;
    if (f === 0) warn.push('메인 화면 대표 사례가 하나도 없어요');
    if (!cids[data.home.heroCase]) warn.push('메인 첫 화면 사진으로 고른 사례가 없어서, 대표 사례 첫 번째를 보여 줘요');
    return { errors: errs, warnings: warn };
  }

  return { build: build, check: check, FONTS: FONTS, esc: esc, flat: flat, digits: digits, safeUrl: safeUrl, ro: ro };
});
