.PHONY: tests start-container ssh-test-build ssh-test-stop container-logs ssh-test-ip

SSH_TEST_IMAGE := fleethub-ssh-test
SSH_TEST_CONTAINER := fleethub-ssh-test
SSH_TEST_PORT := 2222
SSH_TEST_PASSWORD := root

AUTHORIZE_SERVICE_URL = http://authorize:8201
FLEET_SERVICE_URL = http://fleet:8101

tests: start-container
	@echo "Запускаем integration-тесты ssh..."
	PYTHONPATH=. \
	AUTHORIZE_SERVICE_URL=$(AUTHORIZE_SERVICE_URL) \
	FLEET_SERVICE_URL=$(FLEET_SERVICE_URL) \
	SSH_TEST_HOST=localhost \
	SSH_TEST_PORT=$(SSH_TEST_PORT) \
	SSH_TEST_USERNAME=root \
	SSH_TEST_PASSWORD=$(SSH_TEST_PASSWORD) \
	pytest -v -s --cov=. --cov-report=term-missing --cov-fail-under=90 ./tests
	@$(MAKE) stop-containers

start-container: stop-containers ssh-test-build
	docker run -d \
		--name $(SSH_TEST_CONTAINER) \
		-p $(SSH_TEST_PORT):22 \
		$(SSH_TEST_IMAGE) \
		bash -c 'echo "root:$(SSH_TEST_PASSWORD)" | chpasswd && exec /usr/sbin/sshd -D'

	@echo "Ждем запуска SSH..."
	@until nc -z localhost $(SSH_TEST_PORT); do \
		echo "Ждем SSH..."; \
		sleep 1; \
	done

ssh-test-build:
	docker build \
		-f Dockerfile.Ubuntu \
		-t $(SSH_TEST_IMAGE) \
		.

stop-containers:
	-docker rm -f $(SSH_TEST_CONTAINER) 2>/dev/null || true

ssh-test-ip:
	@docker inspect -f \
		'{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' \
		$(SSH_TEST_CONTAINER)
