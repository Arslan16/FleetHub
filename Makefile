.PHONY: tree ruff-check ruff-fix docker-start docker-start-daemon docker-stop\
docker-restart k8s-start-dev k8s-pods k8s-logs k8s-delete-pod k8s-delete-deployment k8s-full-clear

tree:
	tree -I .git -I .venv -I node_modules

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
