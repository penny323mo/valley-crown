// Read-only actual software Direct3D WARP device creation. No game/hardware claim.
#include <windows.h>
#include <d3d11.h>
#include <d3d12.h>
#include <dxgi1_4.h>
#include <cstdio>
#pragma comment(lib,"d3d11.lib")
#pragma comment(lib,"d3d12.lib")
#pragma comment(lib,"dxgi.lib")
static void desc(IDXGIAdapter* a) {
 DXGI_ADAPTER_DESC d={};if(a&&SUCCEEDED(a->GetDesc(&d))){char name[512]={};WideCharToMultiByte(CP_UTF8,0,d.Description,-1,name,sizeof(name),nullptr,nullptr);printf("Adapter=%s VendorId=0x%x DeviceId=0x%x\n",name,d.VendorId,d.DeviceId);}
}
int main() {
 ID3D11Device* d11=nullptr;ID3D11DeviceContext* ctx=nullptr;D3D_FEATURE_LEVEL fl={};
 HRESULT h11=D3D11CreateDevice(nullptr,D3D_DRIVER_TYPE_WARP,nullptr,0,nullptr,0,D3D11_SDK_VERSION,&d11,&fl,&ctx);
 printf("D3D11CreateDevice(WARP)=0x%08lx FeatureLevel=0x%04x\n",static_cast<unsigned long>(h11),static_cast<unsigned>(fl));
 if(SUCCEEDED(h11)){IDXGIDevice* d=nullptr;IDXGIAdapter* a=nullptr;if(SUCCEEDED(d11->QueryInterface(IID_PPV_ARGS(&d)))&&SUCCEEDED(d->GetAdapter(&a)))desc(a);if(a)a->Release();if(d)d->Release();}
 if(ctx)ctx->Release();if(d11)d11->Release();
 IDXGIFactory4* f=nullptr;IDXGIAdapter* a=nullptr;ID3D12Device* d12=nullptr;
 HRESULT hf=CreateDXGIFactory1(IID_PPV_ARGS(&f));HRESULT ha=E_FAIL,h12=E_FAIL;
 if(SUCCEEDED(hf)){ha=f->EnumWarpAdapter(IID_PPV_ARGS(&a));if(SUCCEEDED(ha)){desc(a);h12=D3D12CreateDevice(a,D3D_FEATURE_LEVEL_11_0,IID_PPV_ARGS(&d12));}}
 printf("CreateDXGIFactory1=0x%08lx EnumWarpAdapter=0x%08lx D3D12CreateDevice(WARP)=0x%08lx\n",static_cast<unsigned long>(hf),static_cast<unsigned long>(ha),static_cast<unsigned long>(h12));
 if(d12)d12->Release();if(a)a->Release();if(f)f->Release();
 return SUCCEEDED(h11)&&SUCCEEDED(h12)?0:1;
}
