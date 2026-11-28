import torch, torchvision
print("torch", torch.__version__, "cuda build", torch.version.cuda, "torchvision", torchvision.__version__)
print("cuda available:", torch.cuda.is_available())
if torch.cuda.is_available():
    print("device:", torch.cuda.get_device_name(0))
    x = torch.randn(4096, 4096, device="cuda")
    y = (x @ x).sum().item()
    print("matmul ok, mem alloc MiB:", torch.cuda.memory_allocated() // 2**20)
    net = torch.nn.Sequential(torch.nn.Conv2d(3, 12, 5, padding=2), torch.nn.ReLU(), torch.nn.MaxPool2d(2),
                              torch.nn.Conv2d(12, 24, 5, padding=2), torch.nn.ReLU(), torch.nn.MaxPool2d(2)).cuda()
    out = net(torch.randn(8, 3, 200, 200, device="cuda"))
    print("cnn out shape", tuple(out.shape), "(expect (8,24,50,50))")
    out.sum().backward(); torch.cuda.synchronize(); print("backward ok")
