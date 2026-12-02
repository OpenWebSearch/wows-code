# the repo already contains everything pre-installed. In case you want to modify something, you can still do this below
# The base image is build from https://github.com/OpenWebSearch/wows-code/blob/main/ecir27/template-new-approach/Dockerfile.dev
FROM ghcr.io/openwebsearch/wows-code/ecir-2027-pyterrier:latest

ADD requirements.txt /tmp/requirements.txt

RUN pip install -r /tmp/requirements.txt

RUN python3 -c 'from tira.third_party_integrations import ensure_pyterrier_is_loaded; ensure_pyterrier_is_loaded(patch_ir_datasets=True, is_offline=False)'

ADD index.py /index.py
