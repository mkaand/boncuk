#include "ZipInflate.h"
#include <zlib.h>
int boncuk_inflate(const uint8_t *src,size_t src_count,uint8_t *dst,size_t dst_count){
    z_stream z={0};
    z.next_in=(Bytef*)src;z.avail_in=(uInt)src_count;
    z.next_out=dst;z.avail_out=(uInt)dst_count;
    if(inflateInit2(&z,-MAX_WBITS)!=Z_OK)return 1;
    int status=inflate(&z,Z_FINISH);
    int ok=status==Z_STREAM_END && z.total_out==dst_count && z.total_in==src_count;
    inflateEnd(&z);return ok?0:1;
}
uint32_t boncuk_crc(const uint8_t *src,size_t count){return (uint32_t)crc32(0,src,(uInt)count);}

#include <sys/resource.h>
double boncuk_cpu_seconds(void){
    struct rusage r;
    if(getrusage(RUSAGE_SELF,&r)!=0)return -1;
    return r.ru_utime.tv_sec+r.ru_utime.tv_usec/1000000.0+r.ru_stime.tv_sec+r.ru_stime.tv_usec/1000000.0;
}
uint64_t boncuk_peak_rss(void){
    struct rusage r;
    return getrusage(RUSAGE_SELF,&r)==0?(uint64_t)r.ru_maxrss:0;
}
