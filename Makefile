.PHONY: tree count ruff-check ruff-fix docker-start docker-start-daemon docker-stop\
docker-restart k8s-apply k8s-start-dev k8s-pods k8s-logs k8s-delete-pod \
k8s-delete-deployment k8s-full-clear test

tree:
	tree -I .git -I .venv -I node_modules -I __pycache__

count:
	cloc . --include-ext=py,ts,tsx,go,yaml --exclude-dir=.venv,.env,__pycache__,.git,node_modules

ruff-check:
	uv run ruff check

ruff-fix:
	uv run ruff check --fix

docker-stop:
	docker compose down

docker-start: docker-stop
	docker compose up --build

docker-start-daemon: docker-stop
	docker compose up --build -d

docker-restart:
	docker compose up --build -d $(filter-out $@,$(MAKECMDGOALS))

k8s-apply:
	kubectl apply -f k8s/namespace.yaml

	kubectl apply -f k8s/config/authorize-config.yaml
	kubectl apply -f k8s/config/authorize-secrets.yaml
	kubectl apply -f k8s/config/fleet-config.yaml
	kubectl apply -f k8s/config/fleet-secrets.yaml
	kubectl apply -f k8s/config/agent-gateway-config.yaml
	kubectl apply -f k8s/config/agent-gateway-secrets.yaml
	kubectl apply -f k8s/config/frontend-config.yaml
	kubectl apply -f k8s/config/redis-config.yaml

	kubectl apply -f k8s/database/authorize-postgres.yaml
	kubectl apply -f k8s/database/fleet-postgres.yaml
	kubectl apply -f k8s/database/agent-gateway-postgres.yaml

	kubectl apply -f k8s/redis/deployment.yaml
	kubectl apply -f k8s/redis/service.yaml

	kubectl apply -f k8s/elk/elasticsearch-pvc.yaml
	kubectl apply -f k8s/elk/elasticsearch.yaml
	kubectl apply -f k8s/elk/elasticsearch-service.yaml
	kubectl apply -f k8s/elk/logstash-config.yaml
	kubectl apply -f k8s/elk/logstash.yaml
	kubectl apply -f k8s/elk/logstash-service.yaml
	kubectl apply -f k8s/elk/kibana.yaml
	kubectl apply -f k8s/elk/kibana-service.yaml

	kubectl apply -f k8s/authorize/deployment.yaml
	kubectl apply -f k8s/authorize/service.yaml

	kubectl apply -f k8s/fleet/deployment.yaml
	kubectl apply -f k8s/fleet/service.yaml

	kubectl apply -f k8s/agent-gateway/deployment.yaml
	kubectl apply -f k8s/agent-gateway/service.yaml

	kubectl apply -f k8s/frontend/deployment.yaml
	kubectl apply -f k8s/frontend/service.yaml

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

k8s-full-clear:
	-kubectl delete namespace fleethub

test:
	@echo "Запуск тестов для $(filter-out $@,$(MAKECMDGOALS))"
	@for service in $(filter-out $@,$(MAKECMDGOALS)); do \
		$(MAKE) -C services/$$service tests; \
	done

%:
	@:
