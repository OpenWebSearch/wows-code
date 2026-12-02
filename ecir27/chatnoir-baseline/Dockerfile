FROM ubuntu:noble

RUN apt-get update \
	&& apt-get install -y --no-install-recommends git openjdk-21-jdk-headless python3 python3-venv \
	&& rm -rf /var/lib/apt/lists/*

# Ubuntu noble does not allow pip to install into the system Python (PEP 668), so we use a virtual environment.
RUN python3 -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

ADD requirements.txt /tmp/requirements.txt

RUN pip install -r /tmp/requirements.txt
