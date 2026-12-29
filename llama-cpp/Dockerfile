# Build stage: compile llama.cpp specifically for NVIDIA Titan X (Pascal, sm_61)
FROM nvidia/cuda:12.6.3-devel-ubuntu22.04 AS build

ARG LLAMA_CPP_REF=master
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    cmake \
    build-essential \
    ca-certificates \
    libcurl4-openssl-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /src
RUN git clone --depth 1 --branch "${LLAMA_CPP_REF}" https://github.com/ggml-org/llama.cpp.git

WORKDIR /src/llama.cpp
RUN ln -sf /usr/local/cuda/lib64/stubs/libcuda.so /usr/local/cuda/lib64/stubs/libcuda.so.1 \
    && cmake -B build \
    -DGGML_CUDA=ON \
    -DCMAKE_CUDA_ARCHITECTURES="61" \
    -DLLAMA_CURL=ON \
    -DBUILD_SHARED_LIBS=ON \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_EXE_LINKER_FLAGS="-L/usr/local/cuda/lib64/stubs -Wl,-rpath-link,/usr/local/cuda/lib64/stubs" \
    -DCMAKE_SHARED_LINKER_FLAGS="-L/usr/local/cuda/lib64/stubs -Wl,-rpath-link,/usr/local/cuda/lib64/stubs" \
    && cmake --build build --config Release -j"$(nproc)" --target llama-server llama-cli \
    && rm -f /usr/local/cuda/lib64/stubs/libcuda.so.1

# Runtime stage: slim CUDA 12.6 runtime image
FROM nvidia/cuda:12.6.3-runtime-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive \
    LD_LIBRARY_PATH=/app:/usr/local/cuda/lib64 \
    PATH=/app:$PATH

RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    libcurl4 \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY --from=build /src/llama.cpp/build/bin/llama-server /app/llama-server
COPY --from=build /src/llama.cpp/build/bin/llama-cli /app/llama-cli
COPY --from=build /src/llama.cpp/build/bin/*.so* /app/

RUN mkdir -p /models

EXPOSE 8080

ENTRYPOINT ["/app/llama-server"]
CMD ["--host", "0.0.0.0", "--port", "8080", "-ngl", "99", "-c", "8192", "-m", "/models/Qwen3-8B-Q4_K_M.gguf"]
