.PHONY: tree count ruff-check ruff-fix docker-start docker-start-daemon docker-stop\
docker-restart k8s-apply k8s-start-dev k8s-pods k8s-logs k8s-delete-pod \
k8s-delete-deployment k8s-full-clear test test-all docker-prune zip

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

test:
	@echo "Запуск тестов для $(filter-out $@,$(MAKECMDGOALS))"
	@for service in $(filter-out $@,$(MAKECMDGOALS)); do \
		$(MAKE) -C services/$$service tests; \
	done

test-all:
	@$(MAKE) test authorize agent-gateway fleet monitoring ssh

zip:
	git archive -o fleethub.zip dev

%:
	@:
