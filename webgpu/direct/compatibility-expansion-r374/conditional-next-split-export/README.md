# R374 exact conditional private native split export
No R374 materialization, import, export, stage, adoption, runtime, browser screenshot, push, CI or public deployment was executed by this preparer. R366 is the actual comparator: export receipt f500b24ae6b48ff8c5c88dce395a50918a2948313973db5eef8bfb077f85c7a2, 283176184-byte pack 0660afd54c50a7a99081821f1bd5669b63834af573fc61b9f9c23364d0851cc9. Read-only inventory proves all 2,618 actual entry hashes, 752 compiled scripts, 45 raw shaders, 151 art/credits source paths (82 binaries), 405 packed imports, the 1201 UID bytes unchanged. The reviewed R374 source overlay changes 8 existing GDScript paths; no shader/raw/resource paths/imports/UID additions. Future export requires exactly those eight changed GDSCs, the other 744 compiled and all 45 raw shaders byte-identical; every other entry exact except two R361→R366 observed 4-byte serializer metadata fields at the same offsets in two otherwise byte-exact scene resources, same source scene bytes. Unknown new difference HOLD, no automatic retry.
 
R374 exact conditional composed source receipt fdbc569d93977cb78663a06f215fde38ca0ef6a03083f5628d7f929cfc7ff7d2; import seal 2cecbf565b88b18040b4166d87446b6f28d55f5f3ec3ab60cb29de2a6ba35010 requires 10 actual direct parser checks and one official clean import. No actual source/import yet.
 
After actual R374 materialization/import only:
 
    python vc-r374-split-private-six-web-prep/freeze_after_actual_import.py --source vc-r374-integrated-private-source --source-sha <actual source receipt SHA> --import-sha <actual import receipt SHA>
    python vc-r374-split-private-six-web-prep/recipe.py disk-plan
 
Freeze independently audits 2667 source/810 import/3569 full/1201 UID, logs, source patches, baseline actual R366 all paths/pack, and seal. Fresh estimated guard workspace 242809890 B and /tmp 459659686 B; currently insufficient /tmp ~144 MB and workspace will shrink after R374 import. **Do not run if guard fails**. Recover only verified obsolete reconstructible derivative storage; preserve exact R366 comparator, all original/raw/user source and evidence, not remote.
 
    python vc-r374-split-private-six-web-prep/recipe.py export vc-r374-split-native-only-export --artifact-root /tmp/vc-r374-native-export-artifacts
 
After one clean actual export and exact pack delta gate, use actual export SHA:
 
    python vc-r374-split-private-six-web-prep/recipe.py stage /tmp/vc-r374-native-original-stage vc-r374-split-native-only-export --export-sha <actual export receipt SHA> --route-receipt vc-r229-integrated-private-source/actual-native-paid-horse-receipt.json --route-sha 48844e07513f7bc0991aafc7861dec9cf9afa73ab3be8c990c97d013b325e775 --route-log vc-r229-integrated-private-source/actual-native-horse.log --route-check-log vc-r229-integrated-private-source/actual-native-horse-check.log
 
Then one exclusive adoption:
 
    python vc-r237-split-private-output-prep/adopt_split_stage_once.py --base-stage /tmp/vc-r374-native-original-stage --export vc-r374-split-native-only-export --source-receipt vc-r374-integrated-private-source/source-receipt.json --import-receipt vc-r374-integrated-private-source/actual-import-receipt.json --boot-template vc-r374-split-private-six-web-prep/native-only-boot.template.mjs --stage-sha <actual stage SHA> --export-sha <actual export SHA> --source-sha <actual source SHA> --import-sha <actual import SHA> --boot-sha e581c059e8cefbcffbd0ac1f5abdb55664368f296df9b76771cfde68171d3257 --revision 374 --out /tmp/vc-r374-native-adoption-stage
 
Preserves exactly the prior 16 flags, default private 2/4 explicit 6, same native-only host, previous stage geometry, no new authority. Actual future runtime only can prove new native scene/rendering or gameplay.
