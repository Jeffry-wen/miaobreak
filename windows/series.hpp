// MiaoBreak · Jeffry＆Lumos
#pragma once
#include "platform.hpp"
#include <winhttp.h>
#include <wincrypt.h>
#include <memory>
#include <set>

namespace miao {
struct KittenInfo {
    wstring name, greeting;
    int scene, art;
};
#include "kittens.hpp"
static_assert(std::size(Kittens)==CatCount && std::size(PageTitles)==PageCount);
constexpr int FirstExtra = 110 + 2*CatCount;
constexpr size_t MaxBytes = 16*1024*1024;

struct Series {
    unsigned revision=0;
    std::vector<std::string> keys, images;
    std::vector<KittenInfo> cats;
    std::vector<wstring> titles;
    std::string digest;

    const KittenInfo& cat(unsigned id) const {
        return id<CatCount ? Kittens[id] : cats.at(id-CatCount);
    }
    wstring title(unsigned page) const {
        return page<PageCount ? PageTitles[page] : titles.at(page-PageCount);
    }
    static unsigned number(const std::string& value) {
        if (value.empty() || value.size()>9 || value[0]=='0'
                || value.find_first_not_of("0123456789")!=std::string::npos) return 0;
        return unsigned(std::stoul(value));
    }
    static wstring label(const std::string& value, size_t limit) {
        auto size=MultiByteToWideChar(CP_UTF8,MB_ERR_INVALID_CHARS,value.data(),int(value.size()),nullptr,0);
        if (!size || size>int(2*limit)) return {};
        wstring result(size,0);
        MultiByteToWideChar(CP_UTF8,MB_ERR_INVALID_CHARS,value.data(),int(value.size()),result.data(),size);
        size_t chars=0;
        for (auto c : result) {
            if (c<32 || (c>=127 && c<=159) || (c>=0x2028 && c<=0x202e)) return {};
            if (!IS_LOW_SURROGATE(c)) ++chars;
        }
        return chars>limit || result.find_first_not_of(L' ')==wstring::npos ? wstring() : result;
    }
    // Parse into a fresh object. Never change the live collection on failure.
    bool parse(const std::string& data, bool checkImages) {
        if (data.size()<32 || data.size()>MaxBytes) return false;
        size_t end=data.size()-32, pos=0;
        BYTE hash[32];
        DWORD len=sizeof(hash);
        if (!CryptHashCertificate2(L"SHA256",0,nullptr,reinterpret_cast<const BYTE*>(data.data()),
                                   DWORD(end),hash,&len) || len!=32 || memcmp(hash,data.data()+end,32))
            return false;
        digest=data.substr(end);
        std::vector<std::string> fields;
        auto line=[&](unsigned n) {
            fields.clear();
            auto stop=data.find('\n',pos);
            if (stop>=end || stop-pos>=511) return false;
            while (pos<=stop) {
                auto to=std::min(data.find('\t',pos),stop);
                fields.push_back(data.substr(pos,to-pos));
                pos=to+1;
            }
            return fields.size()==n;
        };
        if (!line(3) || fields[0]!="MIAO1") return false;
        revision=number(fields[1]);
        unsigned count=number(fields[2]);
        if (!revision || !count || count>MaxExtra || count%PageSize) return false;
        std::set<std::string> ids(std::begin(BuiltInKeys),std::end(BuiltInKeys));
        std::set<wstring> pages(std::begin(PageTitles),std::end(PageTitles));
        for (unsigned i=0;i<count;++i) {
            if (!line(6)) return false;
            auto page=label(fields[0],8), name=label(fields[3],7), greeting=label(fields[4],22);
            if (page.empty() || name.empty() || greeting.empty()) return false;
            if (i%PageSize==0) {
                if (!pages.insert(page).second) return false;
                titles.push_back(page);
            }
            const auto& key=fields[1];
            if (page!=titles.back() || key.empty() || key.size()>32 || key[0]<'a' || key[0]>'z'
                    || key.find_first_not_of("abcdefghijklmnopqrstuvwxyz0123456789_")!=std::string::npos
                    || !ids.insert(key).second) return false;
            auto scene=std::find(std::begin(SceneNames),std::end(SceneNames),fields[2]);
            if (scene==std::end(SceneNames)) return false;
            auto bytes=number(fields[5]);
            static const BYTE header[]={137,80,78,71,13,10,26,10,0,0,0,13,73,72,68,82,0,0,3,32,0,0,1,204,8,6};
            static const BYTE tail[]={0,0,0,0,73,69,78,68,174,66,96,130};
            if (bytes<45 || bytes>512*1024 || bytes>end-pos
                    || memcmp(data.data()+pos,header,sizeof(header))
                    || memcmp(data.data()+pos+bytes-sizeof(tail),tail,sizeof(tail))) return false;
            if (checkImages) {
                auto stream=SHCreateMemStream(reinterpret_cast<const BYTE*>(data.data()+pos),bytes);
                if (!stream) return false;
                bool ok;
                {
                    Gdiplus::Bitmap bitmap(stream);
                    ok=bitmap.GetLastStatus()==Gdiplus::Ok && bitmap.GetWidth()==800 && bitmap.GetHeight()==460;
                }
                stream->Release();
                if (!ok) return false;
            }
            cats.push_back({name,greeting,110+int(scene-std::begin(SceneNames)),FirstExtra+int(i)});
            keys.push_back(key);
            images.emplace_back(data,pos,bytes);
            pos+=bytes;
        }
        return pos==end;
    }
    static std::string cached(const Store& data) {
        if (data.dir.empty()) return {};
        auto f=_wfopen(data.file(L"series.miao").c_str(),L"rb");
        if (!f) return {};
        std::string bytes;
        if (std::fseek(f,0,SEEK_END)==0) {
            auto n=std::ftell(f);
            if (n>0 && n<=long(MaxBytes)) {
                bytes.resize(n);
                std::rewind(f);
                if (std::fread(bytes.data(),1,n,f)!=size_t(n)) bytes.clear();
            }
        }
        std::fclose(f);
        return bytes;
    }
};

struct HttpHandle {
    HINTERNET h;
    ~HttpHandle() { if (h) WinHttpCloseHandle(h); }
};

template<class ReadResponse>
bool githubRequest(const wchar_t* host, const wchar_t* path, const wchar_t* method,
                   DWORD expected, ReadResponse readResponse) {
    HttpHandle session{WinHttpOpen(L"MiaoBreak-Series/1",WINHTTP_ACCESS_TYPE_DEFAULT_PROXY,
                                   WINHTTP_NO_PROXY_NAME,WINHTTP_NO_PROXY_BYPASS,0)};
    if (!session.h || !WinHttpSetTimeouts(session.h,6000,8000,12000,12000)) return false;
    HttpHandle connection{WinHttpConnect(session.h,host,INTERNET_DEFAULT_HTTPS_PORT,0)};
    if (!connection.h) return false;
    const wchar_t* accept[]={L"application/vnd.github.raw+json",nullptr};
    HttpHandle request{WinHttpOpenRequest(connection.h,method,path,nullptr,WINHTTP_NO_REFERER,
                                        expected==200 ? accept : WINHTTP_DEFAULT_ACCEPT_TYPES,
                                        WINHTTP_FLAG_SECURE|WINHTTP_FLAG_REFRESH)};
    DWORD disable=WINHTTP_DISABLE_REDIRECTS|WINHTTP_DISABLE_COOKIES;
    if (!request.h || !WinHttpSetOption(request.h,WINHTTP_OPTION_DISABLE_FEATURE,&disable,sizeof(disable))
            || !WinHttpSendRequest(request.h,nullptr,0,nullptr,0,0,0)
            || !WinHttpReceiveResponse(request.h,nullptr)) return false;
    DWORD code=0,len=sizeof(code);
    return WinHttpQueryHeaders(request.h,WINHTTP_QUERY_STATUS_CODE|WINHTTP_QUERY_FLAG_NUMBER,
                               nullptr,&code,&len,nullptr) && code==expected && readResponse(request.h);
}

inline bool fetchSeries(std::string& bytes) {
    auto readPack=[&](HINTERNET request) {
        bytes.clear();
        char buffer[32768];
        DWORD read=0;
        while (WinHttpReadData(request,buffer,sizeof(buffer),&read)) {
            if (!read) return !bytes.empty();
            if (bytes.size()+read>MaxBytes) return false;
            bytes.append(buffer,read);
        }
        return false;
    };
    return githubRequest(L"raw.githubusercontent.com",L"/Jeffry-wen/miaobreak/main/series/collection.miao",
                         L"GET",200,readPack)
        || githubRequest(L"api.github.com",L"/repos/Jeffry-wen/miaobreak/contents/series/collection.miao?ref=main",
                         L"GET",200,readPack);
}

inline bool fetchRelease(wstring& location) {
    // Only inspect the redirect header. Never follow its URL or fetch an installer.
    return githubRequest(L"github.com",L"/Jeffry-wen/miaobreak/releases/latest",L"HEAD",302,
        [&](HINTERNET request) {
            wchar_t header[192]{};
            DWORD size=sizeof(header);
            if (!WinHttpQueryHeaders(request,WINHTTP_QUERY_LOCATION,nullptr,header,&size,nullptr)) return false;
            location.assign(header,size/sizeof(wchar_t));
            return true;
        });
}

// Each worker owns its result independently of the window lifetime.
template<class Data, bool (*Fetch)(Data&)>
class Download {
    HANDLE worker=nullptr;
    std::shared_ptr<Data> data;
    static DWORD WINAPI run(void* context) {
        std::unique_ptr<std::shared_ptr<Data>> result(static_cast<std::shared_ptr<Data>*>(context));
        try { return Fetch(**result) ? 1 : 0; }
        catch (...) { return 0; }
    }
public:
    ~Download() { if (worker) CloseHandle(worker); }
    bool pending() const { return worker!=nullptr; }
    bool start() {
        if (pending()) return false;
        data=std::make_shared<Data>();
        auto context=new std::shared_ptr<Data>(data);
        worker=CreateThread(nullptr,0,run,context,0,nullptr);
        if (!worker) delete context;
        return pending();
    }
    template<class OnFinish> bool poll(OnFinish finish) {
        if (!worker || WaitForSingleObject(worker,0)!=WAIT_OBJECT_0) return false;
        DWORD ok=0;
        GetExitCodeThread(worker,&ok);
        CloseHandle(worker);
        worker=nullptr;
        finish(ok==1 ? data.get() : nullptr);
        data.reset();
        return true;
    }
};
} // namespace miao
