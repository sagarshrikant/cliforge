# cliforge v1 build, test and docs image: GCC 14, CMake, Ninja, cmocka 2.0.4,
# Sphinx + sphinx-needs. Build it from the repo root with: scripts/dev.sh image
FROM debian:trixie

ENV DEBIAN_FRONTEND=noninteractive \
    LANG=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    CC=gcc-14 \
    PYTHONDONTWRITEBYTECODE=1

RUN apt-get update -qq && \
    apt-get install -y --no-install-recommends \
        ca-certificates \
        cmake \
        curl \
        gcc-14 \
        git \
        libc6-dev \
        ninja-build \
        python3 \
        python3-venv \
        xz-utils \
    && rm -rf /var/lib/apt/lists/*

# cmocka 2.x is not packaged for Debian, so build the pinned release from source.
ARG CMOCKA_VERSION=2.0.4
ARG CMOCKA_SHA256=3791c0dbdb3f685a6f199c1f80b75a02b3eb5f43c807163eb7e684f2342a6565
RUN curl -fsSLo /tmp/cmocka.tar.xz "https://cmocka.org/files/2.0/cmocka-${CMOCKA_VERSION}.tar.xz" && \
    echo "${CMOCKA_SHA256}  /tmp/cmocka.tar.xz" | sha256sum -c - && \
    tar -xf /tmp/cmocka.tar.xz -C /tmp && \
    cmake -S "/tmp/cmocka-${CMOCKA_VERSION}" -B /tmp/cmocka-build -G Ninja \
        -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr/local && \
    cmake --build /tmp/cmocka-build && \
    cmake --install /tmp/cmocka-build && \
    ldconfig && \
    rm -rf /tmp/cmocka*

# Sphinx and sphinx-needs in their own venv, pinned by requirements-docs.txt.
COPY requirements-docs.txt /tmp/requirements-docs.txt
RUN python3 -m venv /opt/docs-venv && \
    /opt/docs-venv/bin/pip install --no-cache-dir -r /tmp/requirements-docs.txt && \
    rm /tmp/requirements-docs.txt

WORKDIR /work
CMD ["/bin/bash"]
