.PHONY: tree count ruff-check ruff-fix docker-start docker-start-daemon docker-stop\
docker-restart k8s-apply k8s-start-dev k8s-pods k8s-logs k8s-delete-pod k8s-gen-secrets-yaml \
k8s-delete-deployment k8s-full-clear test test-all docker-prune zip tls-docker tls-k8s

TLS_DIR := conf/nginx/certs

tree:
	tree -I .git -I .venv -I node_modules -I __pycache__

count:
	cloc . --include-ext=py,ts,tsx,go,yaml,md --exclude-dir=.venv,.env,__pycache__,.git,node_modules

ruff-check:
	uv run ruff check

ruff-fix:
	uv run ruff check --fix

docker-prune:
	docker image prune -f
	docker builder prune -f

docker-stop:
	docker compose -f docker/compose.yaml down

docker-start: docker-stop docker-prune
	docker compose -f docker/compose.yaml up --build

docker-start-daemon: docker-stop docker-prune
	docker compose -f docker/compose.yaml up --build -d

docker-restart:
	docker compose -f docker/compose.yaml up --build -d $(filter-out $@,$(MAKECMDGOALS))

k8s-apply:
	kubectl apply -f k8s/namespace.yaml

	kubectl apply -f k8s/services/authorize
	kubectl apply -f k8s/services/fleet
	kubectl apply -f k8s/services/agent-gateway
	kubectl apply -f k8s/services/frontend

	kubectl apply -f k8s/redis
	kubectl apply -f k8s/rabbitmq

	kubectl apply -f k8s/elk/elasticsearch
	kubectl apply -f k8s/elk/logstash
	kubectl apply -f k8s/elk/kibana

	kubectl apply -f k8s/ingress.yaml

k8s-start-dev:
	skaffold dev

k8s-pods:
	kubectl get pods -n fleethub

k8s-logs:
	kubectl logs -f deployment/$(filter-out $@,$(MAKECMDGOALS)) -n fleethub

k8s-delete-pod:
	kubectl delete pod $(filter-out $@,$(MAKECMDGOALS)) -n fleethub

k8s-delete-deployment:
	kubectl delete deployment $(filter-out $@,$(MAKECMDGOALS)) -n fleethub

k8s-exec:
	kubectl exec -n fleethub -it $(filter-out $@,$(MAKECMDGOALS)) -- sh

k8s-full-clear:
	-kubectl delete namespace fleethub

k8s-gen-secrets-yaml:
	for f in k8s/services/*/example_secrets; do cp -v -- "$$f" "$${f%/*}/02-secrets.yaml"; done
	cp -v k8s/rabbitmq/example_secrets k8s/rabbitmq/02-secrets.yaml

test:
	@echo "Запуск тестов для $(filter-out $@,$(MAKECMDGOALS))"
	@for service in $(filter-out $@,$(MAKECMDGOALS)); do \
		$(MAKE) -C services/$$service tests; \
	done

test-all:
	@$(MAKE) test authorize agent-gateway fleet monitoring ssh

zip:
	git archive -o fleethub.zip dev

tls-docker:
	@$(MAKE) tls TLS_DOMAIN=fleethub.docker
	@echo "Самостоятельно добавьте запись в /etc/hosts: 127.0.0.1 fleethub.docker"

tls-k8s:
	@$(MAKE) tls TLS_DOMAIN=fleethub.k8s
	@kubectl create secret tls fleethub-tls \
		--cert="$(TLS_DIR)/fleethub.k8s.pem" \
		--key="$(TLS_DIR)/fleethub.k8s-key.pem" \
		--dry-run=client \
		-o yaml \
		-n fleethub | kubectl apply -f -
	@echo "Самостоятельно добавьте запись в /etc/hosts: $$(minikube ip) fleethub.k8s"

tls:
	@command -v mkcert >/dev/null 2>&1 || \
		(echo "mkcert не установлен! Установите пакет mkcert"; exit 1)

	@mkdir -p $(TLS_DIR)

	@if [ ! -f "$(TLS_DIR)/$(TLS_DOMAIN).pem" ] || [ ! -f "$(TLS_DIR)/$(TLS_DOMAIN)-key.pem" ]; then \
		echo "Создание TLS сертификата для $(TLS_DOMAIN)..."; \
		mkcert -install; \
		mkcert \
			-cert-file "$(TLS_DIR)/$(TLS_DOMAIN).pem" \
			-key-file "$(TLS_DIR)/$(TLS_DOMAIN)-key.pem" \
			"$(TLS_DOMAIN)"; \
	else \
		echo "TLS сертификат уже существует"; \
	fi

	@echo "TLS настроен для https://$(TLS_DOMAIN)"

%:
	@:
