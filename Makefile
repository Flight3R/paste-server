build:
	rm -rf docker-build-src
	mkdir docker-build-src
	cp -aL src/* docker-build-src/
	docker build -t paste_server_image:$(shell ./increment_version.sh) .
	rm -rf docker-build-src

tag:
	docker tag paste_server_image:$(shell cat version) 192.168.0.2:5000/paste_server_image:$(shell cat version)

push:
	docker push 192.168.0.2:5000/paste_server_image:$(shell cat version)

update:
	sed -i -r "s/paste_server_image:[0-9]+\.[0-9]+\.[0-9]+/paste_server_image:$(shell cat version)/g" deployment.yaml

run:
	docker run -d -p 60005:8000 --name paste_server_container paste_server_image:$(shell cat version)

commit:
	git add .
	git commit -m "deployment $(shell cat version)"

prod:
	$(MAKE) build tag push update commit
