#include <cupti_activity.h>
#include <cstdio>
#include <cstdlib>

static void check(CUptiResult result) {
    if (result == CUPTI_SUCCESS) return;
    const char* message = nullptr;
    cuptiGetResultString(result, &message);
    std::fprintf(stderr, "CUPTI %d %s\n", result, message);
    std::exit(2);
}

static void CUPTIAPI request(uint8_t** data, size_t* size, size_t* limit) {
    *size = 4 << 20;
    *limit = 0;
    *data = static_cast<uint8_t*>(std::malloc(*size));
    if (!*data) std::abort();
}

static void CUPTIAPI complete(CUcontext ctx, uint32_t stream, uint8_t* data,
                              size_t, size_t valid) {
    CUpti_Activity* record = nullptr;
    CUptiResult result;
    while ((result = cuptiActivityGetNextRecord(data, valid, &record)) == CUPTI_SUCCESS) {
        if (record->kind != CUPTI_ACTIVITY_KIND_CONCURRENT_KERNEL) continue;
        auto k = reinterpret_cast<CUpti_ActivityKernel9*>(record);
        std::printf("kernel,%u,%u,%d,%d,%d,%d,%d,%d,%llu,%llu,%s\n",
                    k->deviceId, k->streamId, k->gridX, k->gridY, k->gridZ,
                    k->blockX, k->blockY, k->blockZ, (unsigned long long)k->start,
                    (unsigned long long)k->end, k->name);
    }
    if (result != CUPTI_ERROR_MAX_LIMIT_REACHED) check(result);
    size_t dropped = 0;
    check(cuptiActivityGetNumDroppedRecords(ctx, stream, &dropped));
    std::printf("dropped,%zu\n", dropped);
    std::fflush(stdout);
    std::free(data);
}

extern "C" void begin_trace() {
    check(cuptiActivityRegisterCallbacks(request, complete));
    check(cuptiActivityEnable(CUPTI_ACTIVITY_KIND_CONCURRENT_KERNEL));
}
extern "C" void end_trace() {
    check(cuptiActivityDisable(CUPTI_ACTIVITY_KIND_CONCURRENT_KERNEL));
    check(cuptiActivityFlushAll(0));
}
