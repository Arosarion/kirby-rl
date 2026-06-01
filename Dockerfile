FROM --platform=linux/amd64 ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-dev \
    cmake \
    build-essential \
    git \
    libsdl2-dev \
    libpng-dev \
    libavcodec-dev \
    libavformat-dev \
    libavutil-dev \
    libswscale-dev \
    libedit-dev \
    liblua5.4-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

RUN pip3 install pygba cffi setuptools cached-property
RUN pip3 uninstall -y mgba || true

RUN git clone https://github.com/mgba-emu/mgba.git /mgba && \
    cd /mgba && \
    mkdir build && \
    cd build && \
    cmake -DBUILD_PYTHON=ON -DBUILD_QT=OFF -DBUILD_SDL=OFF \
          -DUSE_LIBZIP=OFF \
          -DUSE_EDITLINE=OFF \
          -DCMAKE_BUILD_TYPE=Release .. && \
    make -j$(nproc) && \
    make install && \
    ldconfig

ENV PYTHONPATH=/mgba/build/python/lib.linux-x86_64-cpython-310:$PYTHONPATH
ENV LD_LIBRARY_PATH=/mgba/build:/usr/local/lib:$LD_LIBRARY_PATH

WORKDIR /app
COPY . /app

CMD ["python3", "agent/train.py"]