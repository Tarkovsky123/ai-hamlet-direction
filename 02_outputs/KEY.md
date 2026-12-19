# 가림 열쇠 (첫 정독 뒤에 열기)

만든 때: 2026-11-01 01:38 (Claude 세션, `tools/build_reading_prep.py`, 팀 코드는 무작위 배정)

## 팀 코드 → 조건

| 팀 코드 | 조건 | run | 받은 자료(입력 manifest) |
|---|---|---|---|
| 팀가 | C4 | `v2-C4-003` | play, theatre, cast |
| 팀나 | C3 | `v2-C3-001` | play, theatre |
| 팀다 | C2 | `v2-C2-001` | play |
| 팀라 | F0 | `v2-F0-001` | play |
| 팀마 | C5 | `v2-C5-001` | play, theatre, cast, city |
| 팀바 | C1 | `v2-C1-001` | play (정의 단계는 자료 없음, 초안부터 희곡) |

## 파일 대응표

| 가림 사본 | 작업 id | 원문(run 기준 경로) | 원문 SHA256 | 바꾼 곳 |
|---|---|---|---|---:|
| 팀가/팀가-A-3-discussion.md | C4-R1-A-discussion-1 | `v2-C4-003/attempts/fbaf50db9afc45b9b8f78b26bc2113fc/public.txt` | 564ebdf862104b93497817273c54a43d6e7cdc316a9ed63c5e1dfa4b768630da | 0 |
| 팀가/팀가-A-1-draft.md | C4-R1-A-draft-0 | `v2-C4-003/attempts/d904f9e1be174edaaae51178a4147edc/public.txt` | 9a903a5f1ecd0086e6200b8359e8ef128bfd37a19892d336795fa80214499d46 | 0 |
| 팀가/팀가-A-4-final.md | C4-R1-A-final-0 | `v2-C4-003/attempts/a8a89ca84ffa495a8bcd5668d47df0b8/public.txt` | 6fc384c9a13fb7e6da6f7082060140acc636eebe5750bd1fe9051e15f56eadf9 | 0 |
| 팀가/팀가-A-2-self_review.md | C4-R1-A-self_review-0 | `v2-C4-003/attempts/0506633a825b4757b0b429cd5256721b/public.txt` | 60eb1faca434163455c322481d3298bf8f02cffc9b94c22a1f3bad5fc0e5533b | 1 |
| 팀가/팀가-B-3-discussion.md | C4-R1-B-discussion-1 | `v2-C4-003/attempts/0e32ea79753c4efc82817e207f0ab4d7/public.txt` | 0dcbf6f3e19371cb2319dbdba3110003f64f18a7ccb0b89c0b19a9abbad4b633 | 4 |
| 팀가/팀가-B-1-draft.md | C4-R1-B-draft-0 | `v2-C4-003/attempts/78b1d493df2e48ac8fd5ceb5d86d827b/public.txt` | d7304f58f3021a0f509971ed979de3134901cf572cf4570bf371e8e5ac0dcc73 | 0 |
| 팀가/팀가-B-4-final.md | C4-R1-B-final-0 | `v2-C4-003/attempts/96aca810cffe49f0af42698aa06e921a/public.txt` | d2f989be68ed4d01788ca0364f48fb12578e7d56fac3fddeadaada8d683d224c | 0 |
| 팀가/팀가-B-2-self_review.md | C4-R1-B-self_review-0 | `v2-C4-003/attempts/69b77b59d9114488a59790dc461a65c6/public.txt` | b9161c0ca29269d03023dbf274485cfab4823526faeffdf18841964f4598c301 | 1 |
| 팀가/팀가-C-3-discussion.md | C4-R1-C-discussion-1 | `v2-C4-003/attempts/0b8e97c8831e48669b8cca3f5fc2af10/public.txt` | e09b0dc680ec11f14ba454844cc9a9bdefeee3e7fa9dedd0f71269b297b40b48 | 0 |
| 팀가/팀가-C-1-draft.md | C4-R1-C-draft-0 | `v2-C4-003/attempts/6e579dcd51434ed9b38ce9991e88df2d/public.txt` | c94f30b25b2ef4f2b533adf0be8daa9d79aec5ad3acd20c2dd8b1a612af1b306 | 0 |
| 팀가/팀가-C-4-final.md | C4-R1-C-final-0 | `v2-C4-003/attempts/dc20e1c2613946bf95a35e69023e00c3/public.txt` | 11c783a5a8eabb89b32d45be4ffd274523f5a526f90986dbbc49e66d257bf54a | 0 |
| 팀가/팀가-C-2-self_review.md | C4-R1-C-self_review-0 | `v2-C4-003/attempts/c54518d5fe0b4c61b273d03097def15c/public.txt` | 6fdd7036cae085cdf0b61d01172e85fda1324325977e3ec3d0a11a01c7d9d31d | 1 |
| 팀나/팀나-A-3-discussion.md | C3-R1-A-discussion-1 | `v2-C3-001/attempts/f86722e16d82433cab6a6f69d8fbdc01/public.txt` | d1a99a95f7ea301213b3c76171ee2a41fc213d9e49d87564407aa362ec5145cc | 2 |
| 팀나/팀나-A-1-draft.md | C3-R1-A-draft-0 | `v2-C3-001/attempts/bbfdcf90b670487592fbfb9f25ea9cf3/public.txt` | a8ea135a2bf04b114d4bf5068ef60c4afc474ffc2355d1051197d798dfd24315 | 0 |
| 팀나/팀나-A-4-final.md | C3-R1-A-final-0 | `v2-C3-001/attempts/8eef93fa925e45c7bea98e2e6107018c/public.txt` | 44e5e2ea60dcf3f46d48df2c6a9ef62b5ef2e3acc852c4d3340e9e8ecbebc8e2 | 3 |
| 팀나/팀나-A-2-self_review.md | C3-R1-A-self_review-0 | `v2-C3-001/attempts/1d9886dae3614cb8ac411e6d4a072030/public.txt` | f4a89181345e7478a411d28493100d937f8c63c84125dd96b92cc4a025dfe447 | 1 |
| 팀나/팀나-B-3-discussion.md | C3-R1-B-discussion-1 | `v2-C3-001/attempts/b6ca13140ecc4ac6b7b293d174a7c954/public.txt` | 17a499418d8de46e898db8e1d7f093d45b2606269256643a83272f71eb4141c7 | 6 |
| 팀나/팀나-B-1-draft.md | C3-R1-B-draft-0 | `v2-C3-001/attempts/0ac3618b54e44ca9a6ba7baec39e8162/public.txt` | fa549e0a090b80eed0441164287bc1c41d59f19e0272a1ec2aa40bfc97c26a82 | 0 |
| 팀나/팀나-B-4-final.md | C3-R1-B-final-0 | `v2-C3-001/attempts/e27fbcfee8c24560a9e509a9998d6aeb/public.txt` | 5cb05798406be5f5446709b188ee276d63815abebb4ba9a7cd3ec127c2dc38c1 | 3 |
| 팀나/팀나-B-2-self_review.md | C3-R1-B-self_review-0 | `v2-C3-001/attempts/734abf1b78fd4942b70af8ff5a15ae10/public.txt` | 969d436b99885b9a4ca5c4719cb0287d86ca72d5691a14a96ebbdf25057dc844 | 1 |
| 팀나/팀나-C-3-discussion.md | C3-R1-C-discussion-1 | `v2-C3-001/attempts/f6a4b1f9401747248aaa289f2b9b0d01/public.txt` | d01283ac3a3fffd2fd8488a390cdc86720b0a6fd08036fb72869ae87aa450572 | 3 |
| 팀나/팀나-C-1-draft.md | C3-R1-C-draft-0 | `v2-C3-001/attempts/83dca9f9b63a42eeae30c4f231851037/public.txt` | 6d45a0fa0a37a87c248ae43fba4957b9206e766b58e8462e5f384c04145ce8f7 | 0 |
| 팀나/팀나-C-4-final.md | C3-R1-C-final-0 | `v2-C3-001/attempts/c69f790e294a45ec88bfbdc066333c6d/public.txt` | ca7a06d50deca06a6e9bcb191466a8cf2127545a24dc8803b78c4e83abd7d6cc | 3 |
| 팀나/팀나-C-2-self_review.md | C3-R1-C-self_review-0 | `v2-C3-001/attempts/4de8f2d22ab8414f94c1f726359de0bb/public.txt` | ef932da122a15956c634f0071f9cc073c054342b4e2822afab94ad1cb2ee30df | 1 |
| 팀다/팀다-A-3-discussion.md | C2-R1-A-discussion-1 | `v2-C2-001/attempts/973753f4350042cf9fe17cc867d9f964/public.txt` | d5f294957f4c1f3d499babba5b1cd7ef12e233ef26b1430b24ffe76b9045fc04 | 0 |
| 팀다/팀다-A-1-draft.md | C2-R1-A-draft-0 | `v2-C2-001/attempts/66721287e4b44ce9b031932e9837f5f8/public.txt` | a4fb434ff2869438d1565beb4035a03e05b99d4a19b9bea384c8c6df189377c6 | 0 |
| 팀다/팀다-A-4-final.md | C2-R1-A-final-0 | `v2-C2-001/attempts/0b8b45c973ba41b8bf98eb59637d6e7a/public.txt` | 14382f7ce3294e20e2eb693f543a5bac10fb9c53ff9f79b887d4700127944582 | 0 |
| 팀다/팀다-A-2-self_review.md | C2-R1-A-self_review-0 | `v2-C2-001/attempts/d21d716ad2f840e1b74df70fe9445f23/public.txt` | f5dc889c41201d70b1f5c04888dc319c98c45cb131718de75e118fcdd982549e | 1 |
| 팀다/팀다-B-3-discussion.md | C2-R1-B-discussion-1 | `v2-C2-001/attempts/f155d7b0c1104f2f968cdcd26cd15aad/public.txt` | 651238af5ec43f2e0c54796ebfed87811affb70a256b8fee3b832431d8b4d57e | 0 |
| 팀다/팀다-B-1-draft.md | C2-R1-B-draft-0 | `v2-C2-001/attempts/5fb42a8df2af459ead88be3872cc4b59/public.txt` | 80280e2d5ecd0bd9b67bf1c98c612ee6ab947cbe5d513a6e4ee5de6b308e8c82 | 0 |
| 팀다/팀다-B-4-final.md | C2-R1-B-final-0 | `v2-C2-001/attempts/9711ffef1bca42389a7628028213ede3/public.txt` | 3be1ca74ed825ba280cf3bd5ab9ce32c7515980b44ac87745d3381fee6c93e21 | 0 |
| 팀다/팀다-B-2-self_review.md | C2-R1-B-self_review-0 | `v2-C2-001/attempts/160ef1c1ba6c4b04b055f73940aa1136/public.txt` | 065bc0810d6581f4f62742f051d94c0f7af4fca7291dd381330ea95be8ea46a9 | 1 |
| 팀다/팀다-C-3-discussion.md | C2-R1-C-discussion-1 | `v2-C2-001/attempts/16060c9a724e4d3ca7aa88065593f417/public.txt` | 6a756beb4659aba259b33ae22ee9be569965ea9cbb2295902c51b33e252f3c8e | 0 |
| 팀다/팀다-C-1-draft.md | C2-R1-C-draft-0 | `v2-C2-001/attempts/bc87a17c66124cdba470a478a090ae61/public.txt` | a25c2ee5fcfefbb4d36f9679bdfa67ae1c6689bcd3c48f6d04a60f4b56b708a7 | 0 |
| 팀다/팀다-C-4-final.md | C2-R1-C-final-0 | `v2-C2-001/attempts/12495dc9bfbd439588f8c3444aef66e2/public.txt` | da51035237ec74ed93b6a00b8b1a227c52d848d6e487f21c080f26ee943c4bbd | 0 |
| 팀다/팀다-C-2-self_review.md | C2-R1-C-self_review-0 | `v2-C2-001/attempts/40c6977162a64dc5bd8ef08649cea97e/public.txt` | 32a0a025d5ab28171640ace870ac6a65adfd9cf5b91a0edcca8bd9e7f750df5e | 1 |
| 팀라/팀라-A-1-free.md | F0-R1-A-free-0 | `v2-F0-001/attempts/9cd03d3efc0d42b2ac828a448005e068/public.txt` | 110716c021988b3584fb4c00dae7543fe689e18680b57b11ea0e261d9b701288 | 0 |
| 팀라/팀라-B-1-free.md | F0-R1-B-free-0 | `v2-F0-001/attempts/90c578bfcda44eddb19faf40abe80af8/public.txt` | 4bfa54f3251f7ffccbfabf25acfffe565d9d5ebe2a17f3e6149bbc2c7911b218 | 0 |
| 팀라/팀라-C-1-free.md | F0-R1-C-free-0 | `v2-F0-001/attempts/9b40a34f9abd44d098bd4b903bd692a3/public.txt` | ec0804b408c11986020712f9592e8afbe5ce6488830799145abb4c420fb1ed9e | 0 |
| 팀마/팀마-A-3-discussion.md | C5-R1-A-discussion-1 | `v2-C5-001/attempts/d19d76096ca74cc9beefd237459f94bb/public.txt` | c8d87444e6624e286513e6dc0cb196a06007c98234c1e01028351776f2902229 | 2 |
| 팀마/팀마-A-1-draft.md | C5-R1-A-draft-0 | `v2-C5-001/attempts/093c00704e684f2599212b5e46ca6498/public.txt` | e094acbc472c4b94b3007e6f1fd9624313f1dca7db899febd2e0ddfe72765583 | 0 |
| 팀마/팀마-A-4-final.md | C5-R1-A-final-0 | `v2-C5-001/attempts/ae096ccdca264bea8df49f540b4a30c6/public.txt` | 20e34ba2a9fcb646908f0cf3ee05bfe5972962fa62a7c08d95e03be0ab51a3bd | 3 |
| 팀마/팀마-A-2-self_review.md | C5-R1-A-self_review-0 | `v2-C5-001/attempts/48bfbf504bcc402aa080f1499ade91f9/public.txt` | 4fc2e4e758beacd5b00512bd89977870f6f31bc3db7b2960b729e131448dd033 | 1 |
| 팀마/팀마-B-3-discussion.md | C5-R1-B-discussion-1 | `v2-C5-001/attempts/375600a6fa2148699cb1d0309ec59ac0/public.txt` | f80c10fdb0896096ac29c205a372a920a587693bbe96c6905a5b0d8a399c6866 | 0 |
| 팀마/팀마-B-1-draft.md | C5-R1-B-draft-0 | `v2-C5-001/attempts/4afd7c0b744c40a2bfcc88a2ecdbde13/public.txt` | 0c7c128dd5db11f287c8c38ec3c263cd51595fc05ef94b87694986763fc962ee | 0 |
| 팀마/팀마-B-4-final.md | C5-R1-B-final-0 | `v2-C5-001/attempts/80c99ee923e6497cbac9f6ff99d099ff/public.txt` | 229faaffac81ed2e08d46a4cb0ff08594181ad101e82407ce1c44aa60a9e804f | 3 |
| 팀마/팀마-B-2-self_review.md | C5-R1-B-self_review-0 | `v2-C5-001/attempts/a9826b9abf8c4c8aafcb039bbd77402d/public.txt` | 2b898fb7dc30027e26048960abb99f43b08ba3bd33c0b961ad430f2b9bafe281 | 1 |
| 팀마/팀마-C-3-discussion.md | C5-R1-C-discussion-1 | `v2-C5-001/attempts/e94c564dcaba4182a8330b49a00f49c4/public.txt` | c8632dcdc55123da37a5a1e649d3c31121d3b2b0b4279c12657102fb86fcc505 | 6 |
| 팀마/팀마-C-1-draft.md | C5-R1-C-draft-0 | `v2-C5-001/attempts/7172461efea64cd599d25f4159e801f2/public.txt` | d26204f514c8e572e1c48e21435ad819effaa397bfb45c4a38403cc470d4b3c3 | 0 |
| 팀마/팀마-C-4-final.md | C5-R1-C-final-0 | `v2-C5-001/attempts/20c9046e93b74faeb2537c656fd82d7f/public.txt` | ef13c80894dc766cb37c2c41c84cf9d5af71b225b39929103090b1b4444f8fb1 | 3 |
| 팀마/팀마-C-2-self_review.md | C5-R1-C-self_review-0 | `v2-C5-001/attempts/e37229f4259645e59846b43a01d123f8/public.txt` | 40b7efbda3481f0142f511c9d05c37aebab223b341a089cd6b333b553825362a | 1 |
| 팀바/팀바-A-0-define.md | C1-R1-A-define-0 | `v2-C1-001/attempts/361785369530460da05cf55d9ed8192d/public.txt` | d5790a0c4174d0087fd816a6d8eee6a22008c52440ca7fba0e53e035aec28979 | 0 |
| 팀바/팀바-A-3-discussion.md | C1-R1-A-discussion-1 | `v2-C1-001/attempts/8d56c7e6959441afac146c13957e48eb/public.txt` | 36cb434fb149d723e74f2c98d80d56e75cb2d8346ec7efadc381729f8ee077c7 | 0 |
| 팀바/팀바-A-1-draft.md | C1-R1-A-draft-0 | `v2-C1-001/attempts/42a5e91360ff4645bdd27f7114f25f17/public.txt` | 28d03cf087d6635e84caaaa887f3af547d03805fe4af65f69c73a4098fd8742b | 1 |
| 팀바/팀바-A-4-final.md | C1-R1-A-final-0 | `v2-C1-001/attempts/f04fe1c53c684ad495567a5e073dd43b/public.txt` | 936f37b7b6a8c3e3467d19e325924a5de9b1dd9662bec66150121d481b9858ca | 0 |
| 팀바/팀바-A-2-self_review.md | C1-R1-A-self_review-0 | `v2-C1-001/attempts/5fd13cf44e9c49dd9bbc377c0127a623/public.txt` | 2d78f9717d4e4ef171c398c0174dcd4dcc16adebbab8352f563daa3f9280f4a5 | 0 |
| 팀바/팀바-B-0-define.md | C1-R1-B-define-0 | `v2-C1-001/attempts/938f0ad66b664e0dba693c5bec9ed853/public.txt` | 5a54acef205e063000e11c64e810d1da423839b43228cb276598bf5b2f31396e | 0 |
| 팀바/팀바-B-3-discussion.md | C1-R1-B-discussion-1 | `v2-C1-001/attempts/4ecb78c676a94cbb8456ccf3d7b60c29/public.txt` | ffafad9c9dcfa6fef7ef11ab618413e781b0934c31b852c3554f4ccf10d2cd1a | 0 |
| 팀바/팀바-B-1-draft.md | C1-R1-B-draft-0 | `v2-C1-001/attempts/038aed7587f34fd7b4249fe11ca30719/public.txt` | 2a229c9e0261e6922c8c513d8e4ead06fcd9c2f1f299b0da080fbd3756786911 | 1 |
| 팀바/팀바-B-4-final.md | C1-R1-B-final-0 | `v2-C1-001/attempts/c89caffa4c2d4ba9a8dde00b94632b5f/public.txt` | 92bfc27fb2c0117c533006152c12a8f0015e9135bfa2dcd8c08e2476c32cbdf0 | 0 |
| 팀바/팀바-B-2-self_review.md | C1-R1-B-self_review-0 | `v2-C1-001/attempts/4d555a3252e2424fa938a5772e6fbd2a/public.txt` | 4664d1a058e4909fce6328460cbc73b8ebdb2cdc3c89b3c509c7b61191f25653 | 2 |
| 팀바/팀바-C-0-define.md | C1-R1-C-define-0 | `v2-C1-001/attempts/cdd79cc44b6b498c920b3ca095225e8c/public.txt` | d447d313ee5f6d35a61d5daca27e267fb390c99aaf3cc5f33aaf26ee2c2dc43d | 0 |
| 팀바/팀바-C-3-discussion.md | C1-R1-C-discussion-1 | `v2-C1-001/attempts/1c6ee5493e224fec893642c584541d66/public.txt` | 568f0139088c3e7a41f81c3fe3e4498ab552de676cb91340c129b8e926a5a459 | 0 |
| 팀바/팀바-C-1-draft.md | C1-R1-C-draft-0 | `v2-C1-001/attempts/a15d02833daf4906a3cca27bfe807c4f/public.txt` | ac52331c72c86be37cb98b3cc20204c9746c72af45968cefa85982209c36abd0 | 1 |
| 팀바/팀바-C-4-final.md | C1-R1-C-final-0 | `v2-C1-001/attempts/cbf25dc79a124465b98f1cb40a12f730/public.txt` | 5efa2d3bb122588eb180aca654ceb27641cfe7b084e34137cabd6f15c7164bda | 0 |
| 팀바/팀바-C-2-self_review.md | C1-R1-C-self_review-0 | `v2-C1-001/attempts/c833e59672e740cf9ca0b2a8b4d1cafc/public.txt` | 1119f8f5e98ae9ea481009403e199936b5a19cf081ae028f06f17c75ac16a833 | 0 |

## 실패·불명 목록 (plan §7-1, 분석 대상 아님·지우지 않음)

- `v2-C4-001`: 9/12 VALIDATED, C4-R1-A-final-0 OUTCOME_UNKNOWN(절전 중 스트림 끊김), B·C final 미호출
- `v2-C4-002`: 11/12 VALIDATED, C4-R1-C-final-0 OUTCOME_UNKNOWN(시간 제한, 절전 뒤 무응답)
- 분석 대상 66회 가운데 CLI 내부 재전송이 있었던 호출: `C3-R1-B-final-0` 1건(run-log). 끼워 넣은 user 턴: 없음.
