/*
 * SPDX-FileCopyrightText: 2026 The WitAqua Project
 * SPDX-License-Identifier: Apache-2.0
 *
 * Parcel::readIntPtr(), which libcacao_client calls and libbinder dropped in
 * "libbinder: remove readIntPtr" (6de807af03) as unused - Sony was the user.
 *
 * It was readAligned<intptr_t>(), and readAligned only ever looks at the width
 * of its type, so readInt32()/readInt64() consume the same bytes and return
 * the same value.  Nothing here touches Parcel's layout, so the class growing
 * or moving its fields since android 11 does not matter - the pointer the blob
 * passes is only ever handed back to a current libbinder.
 */

#include <binder/Parcel.h>

#include <cstdint>

namespace android {

// _ZNK7android6Parcel10readIntPtrEv
extern "C" intptr_t _ZNK7android6Parcel10readIntPtrEv(const Parcel* thiz) {
    static_assert(sizeof(intptr_t) == sizeof(int32_t) ||
                  sizeof(intptr_t) == sizeof(int64_t));

    if constexpr (sizeof(intptr_t) == sizeof(int64_t)) {
        return static_cast<intptr_t>(thiz->readInt64());
    } else {
        return static_cast<intptr_t>(thiz->readInt32());
    }
}

}  // namespace android
