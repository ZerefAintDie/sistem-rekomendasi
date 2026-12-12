# DATA_SCHEMA: isi `deezer-recsys25.tar.gz`

Dibuat otomatis oleh `scripts/01_inspect_archive.py` (streaming, tanpa ekstrak).
File Parquet dikenali dari magic bytes `PAR1`, karena nama file di arsip tidak berakhiran `.parquet`.

## Ringkasan per folder

| Folder | Jumlah file | Ukuran total (GB) | Baris total |
|---|---|---|---|
| `deezer-recsys25/track_embeddings` | 2 | 0.46 | 50,000 |
| `deezer-recsys25/user_sessions` | 500 | 17.57 | 893,222,300 |

## Skema `deezer-recsys25/track_embeddings`

Semua 2 file Parquet di folder ini punya skema yang sama.

| Kolom | Tipe |
|---|---|
| `track_id` | `int64` |
| `art_id` | `int64` |
| `svd` | `struct<list: list<element: struct<item: double> not null> not null>` |
| `audio` | `list<element: double not null>` |

Contoh 5 baris dari `deezer-recsys25/track_embeddings/svd_audio_000000000001` (nilai panjang dipotong):

```
{'track_id': 25067, 'art_id': 19, 'svd': "{'list': [{'item': -0.06869161227220068}, {'item': -0.025804299447098653}, {'ite...", 'audio': '[-0.07090043276548386, -0.09009436517953873, 0.011933356523513794, 0.02182112447...'}
{'track_id': 25076, 'art_id': 20, 'svd': "{'list': [{'item': -0.6218927632795642}, {'item': -0.5433684272841801}, {'item':...", 'audio': '[-0.05948389694094658, -0.07914790511131287, 0.0018359890673309565, 0.1360564678...'}
{'track_id': 25127, 'art_id': 53, 'svd': "{'list': [{'item': -0.8295034057521736}, {'item': 0.22082448856587233}, {'item':...", 'audio': '[-0.07233542948961258, -0.08142631500959396, 0.029719816520810127, 0.05204052850...'}
{'track_id': 25234, 'art_id': 444, 'svd': "{'list': [{'item': -0.04803594066936562}, {'item': -0.98271733143878}, {'item': ...", 'audio': '[-0.06150136888027191, -0.0937126949429512, 0.000980200245976448, 0.119921430945...'}
{'track_id': 25238, 'art_id': 109, 'svd': "{'list': [{'item': -0.347604535439065}, {'item': 0.6272332865255428}, {'item': -...", 'audio': '[-0.07018616795539856, -0.08352291584014893, 0.0010710743954405189, 0.0815951898...'}
```

## Skema `deezer-recsys25/user_sessions`

Semua 500 file Parquet di folder ini punya skema yang sama.

| Kolom | Tipe |
|---|---|
| `user_id` | `int64` |
| `track_id` | `int64` |
| `session_id` | `int64` |
| `ts` | `int64` |

Contoh 5 baris dari `deezer-recsys25/user_sessions/sessions_000000000440` (nilai panjang dipotong):

```
{'user_id': 3697210, 'track_id': 43566, 'session_id': 1070, 'ts': 1701804465}
{'user_id': 3860621, 'track_id': 46582, 'session_id': 810, 'ts': 1693060236}
{'user_id': 2611197, 'track_id': 30107, 'session_id': 716, 'ts': 1699209039}
{'user_id': 1297333, 'track_id': 18630, 'session_id': 516, 'ts': 1692469466}
{'user_id': 1027783, 'track_id': 46117, 'session_id': 367, 'ts': 1690210685}
```

## Semua file

| File | Ukuran (MB) | Baris | Row group |
|---|---|---|---|
| `deezer-recsys25/track_embeddings/svd_audio_000000000000` | 232.0 | 25,000 | 2 |
| `deezer-recsys25/track_embeddings/svd_audio_000000000001` | 232.0 | 25,000 | 2 |
| `deezer-recsys25/user_sessions/sessions_000000000000` | 35.1 | 1,785,253 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000001` | 35.1 | 1,785,466 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000002` | 35.2 | 1,787,000 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000003` | 35.1 | 1,785,447 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000004` | 35.1 | 1,785,672 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000005` | 35.1 | 1,786,115 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000006` | 35.1 | 1,785,909 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000007` | 35.1 | 1,785,096 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000008` | 35.1 | 1,786,365 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000009` | 35.2 | 1,787,332 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000010` | 35.1 | 1,785,672 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000011` | 35.1 | 1,785,635 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000012` | 35.1 | 1,785,160 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000013` | 35.1 | 1,783,819 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000014` | 35.2 | 1,788,499 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000015` | 35.2 | 1,788,665 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000016` | 35.2 | 1,787,692 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000017` | 35.1 | 1,786,553 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000018` | 35.2 | 1,787,221 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000019` | 35.2 | 1,787,666 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000020` | 35.1 | 1,786,016 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000021` | 35.2 | 1,788,158 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000022` | 35.2 | 1,787,241 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000023` | 35.1 | 1,785,168 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000024` | 35.2 | 1,786,687 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000025` | 35.1 | 1,783,647 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000026` | 35.2 | 1,788,152 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000027` | 35.1 | 1,783,887 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000028` | 35.1 | 1,784,159 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000029` | 35.2 | 1,787,908 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000030` | 35.1 | 1,785,264 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000031` | 35.2 | 1,786,981 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000032` | 35.2 | 1,786,988 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000033` | 35.1 | 1,785,489 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000034` | 35.1 | 1,784,945 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000035` | 35.2 | 1,787,024 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000036` | 35.2 | 1,788,211 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000037` | 35.2 | 1,787,576 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000038` | 35.2 | 1,786,968 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000039` | 35.2 | 1,788,027 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000040` | 35.2 | 1,787,338 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000041` | 35.1 | 1,785,752 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000042` | 35.1 | 1,785,039 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000043` | 35.1 | 1,784,567 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000044` | 35.2 | 1,786,647 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000045` | 35.2 | 1,787,495 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000046` | 35.1 | 1,786,466 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000047` | 35.1 | 1,786,490 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000048` | 35.1 | 1,786,070 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000049` | 35.1 | 1,784,653 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000050` | 35.1 | 1,785,948 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000051` | 35.2 | 1,787,062 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000052` | 35.2 | 1,786,650 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000053` | 35.1 | 1,784,754 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000054` | 35.1 | 1,785,485 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000055` | 35.1 | 1,785,963 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000056` | 35.2 | 1,786,862 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000057` | 35.1 | 1,786,102 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000058` | 35.1 | 1,786,061 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000059` | 35.2 | 1,789,009 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000060` | 35.1 | 1,785,469 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000061` | 35.2 | 1,788,845 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000062` | 35.1 | 1,786,215 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000063` | 35.1 | 1,785,281 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000064` | 35.1 | 1,785,302 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000065` | 35.2 | 1,788,119 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000066` | 35.2 | 1,787,959 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000067` | 35.2 | 1,787,484 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000068` | 35.1 | 1,784,440 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000069` | 35.2 | 1,787,887 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000070` | 35.1 | 1,784,820 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000071` | 35.2 | 1,787,569 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000072` | 35.2 | 1,786,881 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000073` | 35.1 | 1,784,857 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000074` | 35.2 | 1,788,045 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000075` | 35.2 | 1,786,939 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000076` | 35.2 | 1,786,723 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000077` | 35.1 | 1,784,566 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000078` | 35.1 | 1,784,879 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000079` | 35.2 | 1,787,023 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000080` | 35.1 | 1,786,434 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000081` | 35.1 | 1,785,718 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000082` | 35.1 | 1,786,106 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000083` | 35.1 | 1,784,759 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000084` | 35.2 | 1,788,158 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000085` | 35.1 | 1,784,758 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000086` | 35.2 | 1,787,962 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000087` | 35.1 | 1,785,866 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000088` | 35.1 | 1,784,129 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000089` | 35.2 | 1,788,086 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000090` | 35.1 | 1,786,266 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000091` | 35.2 | 1,787,146 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000092` | 35.2 | 1,787,302 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000093` | 35.1 | 1,785,648 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000094` | 35.2 | 1,787,016 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000095` | 35.2 | 1,787,302 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000096` | 35.2 | 1,787,071 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000097` | 35.2 | 1,786,633 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000098` | 35.1 | 1,785,235 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000099` | 35.2 | 1,788,066 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000100` | 35.1 | 1,785,949 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000101` | 35.1 | 1,784,231 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000102` | 35.1 | 1,785,478 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000103` | 35.1 | 1,785,625 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000104` | 35.1 | 1,784,346 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000105` | 35.2 | 1,786,587 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000106` | 35.2 | 1,787,212 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000107` | 35.2 | 1,788,439 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000108` | 35.1 | 1,785,870 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000109` | 35.1 | 1,784,632 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000110` | 35.1 | 1,785,541 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000111` | 35.1 | 1,784,994 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000112` | 35.1 | 1,786,037 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000113` | 35.2 | 1,789,751 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000114` | 35.1 | 1,786,016 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000115` | 35.1 | 1,785,516 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000116` | 35.1 | 1,784,348 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000117` | 35.1 | 1,785,563 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000118` | 35.1 | 1,786,020 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000119` | 35.2 | 1,787,057 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000120` | 35.2 | 1,786,857 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000121` | 35.2 | 1,786,929 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000122` | 35.1 | 1,786,168 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000123` | 35.1 | 1,785,766 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000124` | 35.2 | 1,786,627 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000125` | 35.1 | 1,784,460 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000126` | 35.1 | 1,785,204 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000127` | 35.2 | 1,788,965 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000128` | 35.1 | 1,784,657 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000129` | 35.1 | 1,785,858 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000130` | 35.1 | 1,786,485 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000131` | 35.1 | 1,786,247 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000132` | 35.2 | 1,788,635 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000133` | 35.2 | 1,787,966 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000134` | 35.2 | 1,786,685 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000135` | 35.2 | 1,786,520 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000136` | 35.2 | 1,786,810 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000137` | 35.2 | 1,787,888 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000138` | 35.2 | 1,787,092 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000139` | 35.2 | 1,787,077 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000140` | 35.2 | 1,787,145 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000141` | 35.1 | 1,784,676 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000142` | 35.1 | 1,786,020 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000143` | 35.2 | 1,788,634 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000144` | 35.1 | 1,784,087 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000145` | 35.2 | 1,787,095 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000146` | 35.2 | 1,788,121 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000147` | 35.2 | 1,786,806 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000148` | 35.2 | 1,789,565 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000149` | 35.1 | 1,785,307 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000150` | 35.1 | 1,785,928 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000151` | 35.2 | 1,787,699 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000152` | 35.1 | 1,785,668 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000153` | 35.2 | 1,787,748 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000154` | 35.1 | 1,785,855 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000155` | 35.2 | 1,787,087 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000156` | 35.2 | 1,787,449 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000157` | 35.2 | 1,787,162 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000158` | 35.2 | 1,788,875 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000159` | 35.1 | 1,782,763 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000160` | 35.1 | 1,785,814 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000161` | 35.1 | 1,785,212 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000162` | 35.1 | 1,785,745 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000163` | 35.1 | 1,784,809 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000164` | 35.1 | 1,784,878 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000165` | 35.1 | 1,785,430 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000166` | 35.1 | 1,785,982 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000167` | 35.1 | 1,784,097 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000168` | 35.1 | 1,784,856 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000169` | 35.2 | 1,788,165 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000170` | 35.2 | 1,788,328 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000171` | 35.2 | 1,787,453 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000172` | 35.2 | 1,787,322 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000173` | 35.2 | 1,788,109 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000174` | 35.1 | 1,786,118 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000175` | 35.1 | 1,785,872 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000176` | 35.1 | 1,784,219 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000177` | 35.2 | 1,787,528 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000178` | 35.1 | 1,784,761 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000179` | 35.1 | 1,785,231 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000180` | 35.2 | 1,787,597 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000181` | 35.2 | 1,787,191 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000182` | 35.1 | 1,785,980 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000183` | 35.1 | 1,786,288 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000184` | 35.1 | 1,785,807 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000185` | 35.2 | 1,786,610 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000186` | 35.2 | 1,787,461 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000187` | 35.2 | 1,788,532 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000188` | 35.1 | 1,786,324 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000189` | 35.1 | 1,785,692 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000190` | 35.2 | 1,787,433 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000191` | 35.1 | 1,786,534 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000192` | 35.2 | 1,787,189 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000193` | 35.1 | 1,786,250 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000194` | 35.2 | 1,787,846 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000195` | 35.1 | 1,785,807 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000196` | 35.1 | 1,785,822 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000197` | 35.1 | 1,784,861 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000198` | 35.2 | 1,787,370 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000199` | 35.2 | 1,787,735 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000200` | 35.1 | 1,786,551 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000201` | 35.1 | 1,784,905 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000202` | 35.2 | 1,787,287 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000203` | 35.2 | 1,788,037 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000204` | 35.1 | 1,784,606 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000205` | 35.1 | 1,785,356 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000206` | 35.1 | 1,784,560 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000207` | 35.2 | 1,787,281 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000208` | 35.2 | 1,787,251 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000209` | 35.2 | 1,791,291 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000210` | 35.1 | 1,785,569 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000211` | 35.2 | 1,787,191 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000212` | 35.2 | 1,787,502 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000213` | 35.1 | 1,785,231 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000214` | 35.2 | 1,788,606 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000215` | 35.2 | 1,787,400 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000216` | 35.1 | 1,786,178 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000217` | 35.2 | 1,787,835 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000218` | 35.2 | 1,787,030 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000219` | 35.2 | 1,788,607 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000220` | 35.1 | 1,784,596 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000221` | 35.2 | 1,786,894 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000222` | 35.1 | 1,785,062 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000223` | 35.1 | 1,784,735 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000224` | 35.1 | 1,786,169 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000225` | 35.2 | 1,788,663 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000226` | 35.2 | 1,789,483 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000227` | 35.2 | 1,788,996 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000228` | 35.1 | 1,786,288 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000229` | 35.1 | 1,785,162 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000230` | 35.1 | 1,786,052 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000231` | 35.1 | 1,784,596 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000232` | 35.1 | 1,786,133 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000233` | 35.1 | 1,785,672 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000234` | 35.2 | 1,787,095 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000235` | 35.1 | 1,786,193 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000236` | 35.1 | 1,783,887 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000237` | 35.1 | 1,785,370 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000238` | 35.2 | 1,786,743 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000239` | 35.1 | 1,785,149 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000240` | 35.2 | 1,788,393 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000241` | 35.2 | 1,786,838 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000242` | 35.2 | 1,788,786 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000243` | 35.1 | 1,786,179 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000244` | 35.1 | 1,786,113 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000245` | 35.1 | 1,786,581 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000246` | 35.2 | 1,787,246 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000247` | 35.1 | 1,786,723 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000248` | 35.1 | 1,786,679 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000249` | 35.2 | 1,787,724 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000250` | 35.1 | 1,785,134 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000251` | 35.1 | 1,784,791 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000252` | 35.1 | 1,785,932 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000253` | 35.2 | 1,787,212 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000254` | 35.2 | 1,787,336 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000255` | 35.1 | 1,785,122 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000256` | 35.2 | 1,786,565 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000257` | 35.1 | 1,786,651 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000258` | 35.2 | 1,787,588 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000259` | 35.2 | 1,787,337 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000260` | 35.2 | 1,787,876 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000261` | 35.2 | 1,787,632 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000262` | 35.1 | 1,786,602 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000263` | 35.1 | 1,785,637 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000264` | 35.2 | 1,787,992 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000265` | 35.1 | 1,786,525 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000266` | 35.1 | 1,786,387 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000267` | 35.2 | 1,787,396 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000268` | 35.1 | 1,785,192 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000269` | 35.1 | 1,784,651 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000270` | 35.1 | 1,785,666 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000271` | 35.1 | 1,785,387 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000272` | 35.2 | 1,788,318 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000273` | 35.2 | 1,786,769 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000274` | 35.2 | 1,788,763 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000275` | 35.1 | 1,786,228 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000276` | 35.1 | 1,784,799 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000277` | 35.2 | 1,787,263 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000278` | 35.2 | 1,786,895 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000279` | 35.1 | 1,784,968 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000280` | 35.2 | 1,788,606 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000281` | 35.2 | 1,788,636 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000282` | 35.1 | 1,785,163 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000283` | 35.2 | 1,788,815 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000284` | 35.2 | 1,788,544 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000285` | 35.2 | 1,787,172 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000286` | 35.1 | 1,784,957 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000287` | 35.2 | 1,787,313 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000288` | 35.2 | 1,786,978 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000289` | 35.1 | 1,785,080 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000290` | 35.1 | 1,786,212 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000291` | 35.2 | 1,786,807 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000292` | 35.1 | 1,783,677 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000293` | 35.1 | 1,786,479 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000294` | 35.1 | 1,786,197 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000295` | 35.1 | 1,785,714 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000296` | 35.1 | 1,785,091 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000297` | 35.1 | 1,786,085 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000298` | 35.1 | 1,785,444 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000299` | 35.1 | 1,784,355 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000300` | 35.1 | 1,785,564 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000301` | 35.2 | 1,787,938 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000302` | 35.1 | 1,785,136 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000303` | 35.1 | 1,785,745 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000304` | 35.1 | 1,783,957 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000305` | 35.2 | 1,787,707 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000306` | 35.1 | 1,785,765 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000307` | 35.1 | 1,784,563 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000308` | 35.2 | 1,787,928 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000309` | 35.1 | 1,784,846 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000310` | 35.2 | 1,787,223 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000311` | 35.1 | 1,784,204 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000312` | 35.1 | 1,786,131 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000313` | 35.1 | 1,785,204 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000314` | 35.2 | 1,786,766 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000315` | 35.1 | 1,786,004 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000316` | 35.1 | 1,784,090 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000317` | 35.1 | 1,784,830 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000318` | 35.1 | 1,785,661 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000319` | 35.1 | 1,785,182 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000320` | 35.2 | 1,788,373 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000321` | 35.1 | 1,784,483 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000322` | 35.2 | 1,788,520 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000323` | 35.1 | 1,783,853 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000324` | 35.1 | 1,785,012 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000325` | 35.2 | 1,787,445 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000326` | 35.2 | 1,788,395 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000327` | 35.2 | 1,786,941 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000328` | 35.1 | 1,784,804 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000329` | 35.2 | 1,790,267 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000330` | 35.2 | 1,787,213 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000331` | 35.1 | 1,785,808 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000332` | 35.2 | 1,786,921 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000333` | 35.1 | 1,784,865 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000334` | 35.2 | 1,787,304 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000335` | 35.1 | 1,786,303 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000336` | 35.2 | 1,786,882 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000337` | 35.2 | 1,786,729 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000338` | 35.2 | 1,787,403 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000339` | 35.1 | 1,786,652 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000340` | 35.2 | 1,788,213 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000341` | 35.1 | 1,784,940 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000342` | 35.1 | 1,785,784 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000343` | 35.2 | 1,786,942 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000344` | 35.2 | 1,786,547 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000345` | 35.2 | 1,787,923 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000346` | 35.2 | 1,788,986 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000347` | 35.1 | 1,785,750 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000348` | 35.1 | 1,784,223 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000349` | 35.1 | 1,786,385 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000350` | 35.1 | 1,786,209 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000351` | 35.2 | 1,786,868 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000352` | 35.1 | 1,785,181 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000353` | 35.2 | 1,788,060 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000354` | 35.2 | 1,786,785 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000355` | 35.1 | 1,786,224 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000356` | 35.1 | 1,785,240 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000357` | 35.2 | 1,788,394 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000358` | 35.1 | 1,785,582 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000359` | 35.1 | 1,785,935 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000360` | 35.1 | 1,786,238 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000361` | 35.2 | 1,788,287 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000362` | 35.1 | 1,783,642 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000363` | 35.1 | 1,784,259 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000364` | 35.1 | 1,785,832 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000365` | 35.1 | 1,785,432 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000366` | 35.2 | 1,788,003 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000367` | 35.1 | 1,785,656 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000368` | 35.1 | 1,785,694 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000369` | 35.2 | 1,787,948 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000370` | 35.2 | 1,787,499 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000371` | 35.1 | 1,785,791 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000372` | 35.2 | 1,786,969 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000373` | 35.2 | 1,787,480 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000374` | 35.1 | 1,784,871 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000375` | 35.1 | 1,785,005 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000376` | 35.1 | 1,786,420 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000377` | 35.2 | 1,787,106 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000378` | 35.1 | 1,784,404 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000379` | 35.1 | 1,784,269 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000380` | 35.1 | 1,784,151 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000381` | 35.2 | 1,788,703 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000382` | 35.2 | 1,788,377 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000383` | 35.1 | 1,785,162 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000384` | 35.1 | 1,786,413 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000385` | 35.1 | 1,785,836 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000386` | 35.1 | 1,785,797 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000387` | 35.1 | 1,783,734 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000388` | 35.2 | 1,786,532 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000389` | 35.2 | 1,786,890 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000390` | 35.2 | 1,787,956 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000391` | 35.2 | 1,787,294 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000392` | 35.2 | 1,787,044 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000393` | 35.2 | 1,787,020 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000394` | 35.1 | 1,785,684 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000395` | 35.2 | 1,786,722 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000396` | 35.2 | 1,786,990 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000397` | 35.1 | 1,785,190 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000398` | 35.1 | 1,785,667 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000399` | 35.2 | 1,788,331 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000400` | 35.2 | 1,787,665 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000401` | 35.2 | 1,787,600 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000402` | 35.1 | 1,786,295 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000403` | 35.2 | 1,788,223 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000404` | 35.2 | 1,787,590 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000405` | 35.2 | 1,788,439 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000406` | 35.2 | 1,787,314 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000407` | 35.2 | 1,786,814 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000408` | 35.2 | 1,786,880 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000409` | 35.1 | 1,784,567 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000410` | 35.2 | 1,786,855 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000411` | 35.2 | 1,786,795 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000412` | 35.2 | 1,787,346 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000413` | 35.2 | 1,787,404 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000414` | 35.1 | 1,785,544 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000415` | 35.1 | 1,786,256 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000416` | 35.1 | 1,786,070 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000417` | 35.2 | 1,787,515 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000418` | 35.1 | 1,785,013 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000419` | 35.1 | 1,785,211 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000420` | 35.2 | 1,788,388 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000421` | 35.1 | 1,786,577 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000422` | 35.1 | 1,783,337 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000423` | 35.1 | 1,785,706 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000424` | 35.2 | 1,788,137 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000425` | 35.1 | 1,785,715 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000426` | 35.1 | 1,785,370 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000427` | 35.1 | 1,785,374 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000428` | 35.1 | 1,785,816 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000429` | 35.2 | 1,786,969 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000430` | 35.1 | 1,786,590 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000431` | 35.2 | 1,787,601 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000432` | 35.1 | 1,785,228 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000433` | 35.2 | 1,788,047 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000434` | 35.2 | 1,788,473 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000435` | 35.2 | 1,788,185 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000436` | 35.2 | 1,789,445 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000437` | 35.2 | 1,786,646 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000438` | 35.1 | 1,785,234 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000439` | 35.2 | 1,786,765 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000440` | 35.1 | 1,786,641 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000441` | 35.2 | 1,786,895 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000442` | 35.2 | 1,789,722 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000443` | 35.1 | 1,785,297 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000444` | 35.2 | 1,788,325 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000445` | 35.1 | 1,786,249 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000446` | 35.1 | 1,786,333 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000447` | 35.2 | 1,787,928 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000448` | 35.2 | 1,786,954 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000449` | 35.1 | 1,785,197 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000450` | 35.1 | 1,785,142 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000451` | 35.1 | 1,786,474 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000452` | 35.1 | 1,785,897 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000453` | 35.2 | 1,788,717 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000454` | 35.2 | 1,786,662 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000455` | 35.1 | 1,786,085 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000456` | 35.1 | 1,784,215 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000457` | 35.1 | 1,785,048 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000458` | 35.2 | 1,787,836 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000459` | 35.2 | 1,787,698 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000460` | 35.2 | 1,787,427 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000461` | 35.1 | 1,785,738 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000462` | 35.1 | 1,785,819 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000463` | 35.2 | 1,788,374 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000464` | 35.2 | 1,787,525 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000465` | 35.2 | 1,787,199 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000466` | 35.1 | 1,786,273 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000467` | 35.1 | 1,785,459 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000468` | 35.1 | 1,785,470 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000469` | 35.1 | 1,785,864 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000470` | 35.1 | 1,785,736 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000471` | 35.1 | 1,786,311 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000472` | 35.2 | 1,789,472 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000473` | 35.2 | 1,788,061 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000474` | 35.1 | 1,784,504 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000475` | 35.1 | 1,785,739 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000476` | 35.1 | 1,784,223 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000477` | 35.1 | 1,784,429 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000478` | 35.1 | 1,784,051 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000479` | 35.2 | 1,786,513 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000480` | 35.2 | 1,788,257 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000481` | 35.2 | 1,786,751 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000482` | 35.1 | 1,785,100 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000483` | 35.2 | 1,786,951 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000484` | 35.2 | 1,786,491 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000485` | 35.2 | 1,786,592 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000486` | 35.1 | 1,786,107 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000487` | 35.2 | 1,786,608 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000488` | 35.2 | 1,787,000 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000489` | 35.1 | 1,783,676 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000490` | 35.1 | 1,785,970 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000491` | 35.2 | 1,787,689 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000492` | 35.2 | 1,787,318 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000493` | 35.1 | 1,785,994 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000494` | 35.2 | 1,786,824 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000495` | 35.2 | 1,789,463 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000496` | 35.2 | 1,787,116 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000497` | 35.2 | 1,788,036 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000498` | 35.1 | 1,786,069 | 1 |
| `deezer-recsys25/user_sessions/sessions_000000000499` | 35.1 | 1,786,122 | 1 |
