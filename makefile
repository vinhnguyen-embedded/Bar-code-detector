IMAGE := $(word 2,$(MAKECMDGOALS))

.PHONY: test

test:
	@if "$(IMAGE)"=="" (echo Usage: make test image_name.png & exit /b 1)
	@py src\decoder.py --image imgs\$(IMAGE)

%:
	@rem