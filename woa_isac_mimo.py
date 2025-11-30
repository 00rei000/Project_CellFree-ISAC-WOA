"""
WOA for Cell-Free ISAC MIMO: Joint Sensing and Communication Beamforming
Bài toán: Max-min fairness optimization với WOA
"""

import numpy as np
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

class CellFreeISAC:
    """Cell-Free ISAC MIMO System"""
    def __init__(self, L: int, M: int, K: int, T: int, Pmax: float = 1.0):
        """
        L: Số Access Points
        M: Số anten mỗi AP
        K: Số user communication
        T: Số target sensing
        Pmax: Công suất max mỗi AP (W)
        """
        self.L, self.M, self.K, self.T = L, M, K, T
        self.N = L * M  # Tổng số anten
        self.Pmax = Pmax
        
        # Channel matrices (Rayleigh fading)
        self.H_comm = (np.random.randn(K, self.N) + 1j*np.random.randn(K, self.N)) / np.sqrt(2)
        self.H_sense = (np.random.randn(T, self.N) + 1j*np.random.randn(T, self.N)) / np.sqrt(2)
        
        self.sigma2_c = 1e-9  # Noise power communication
        self.sigma2_s = 1e-9  # Noise power sensing
    
    def calc_sinr(self, W: np.ndarray) -> np.ndarray:
        """Tính SINR cho K users"""
        sinr = np.zeros(self.K)
        for k in range(self.K):
            signal = np.abs(self.H_comm[k] @ W[:, k])**2
            interference = sum(np.abs(self.H_comm[k] @ W[:, j])**2 for j in range(self.K) if j != k)
            sinr[k] = signal / (interference + self.sigma2_c)
        return sinr
    
    def calc_snr(self, W: np.ndarray) -> np.ndarray:
        """Tính SNR cho T targets"""
        snr = np.zeros(self.T)
        W_total = W.sum(axis=1)  # Tổng beamforming
        for t in range(self.T):
            snr[t] = np.abs(self.H_sense[t] @ W_total)**2 / self.sigma2_s
        return snr
    
    def normalize_power(self, W: np.ndarray) -> np.ndarray:
        """Normalize để thỏa ràng buộc công suất"""
        W_norm = W.copy()
        for l in range(self.L):
            idx = slice(l*self.M, (l+1)*self.M)
            power = np.sum(np.abs(W_norm[idx, :])**2)
            if power > self.Pmax:
                W_norm[idx, :] *= np.sqrt(self.Pmax / power)
        return W_norm


class WOA:
    """Whale Optimization Algorithm"""
    def __init__(self, system: CellFreeISAC, n_whales: int = 30, max_iter: int = 100):
        self.sys = system
        self.n_whales = n_whales
        self.max_iter = max_iter
        self.dim = system.N * system.K * 2  # Real + Imag parts
        
        # Khởi tạo quần thể
        self.whales = [np.random.randn(self.dim) * 0.1 for _ in range(n_whales)]
        self.best_whale = None
        self.best_fit = -np.inf
        self.history = []
    
    def decode(self, whale: np.ndarray) -> np.ndarray:
        """Chuyển từ vector whale sang beamforming matrix"""
        mid = self.dim // 2
        W_real = whale[:mid].reshape(self.sys.N, self.sys.K)
        W_imag = whale[mid:].reshape(self.sys.N, self.sys.K)
        W = W_real + 1j * W_imag
        return self.sys.normalize_power(W)
    
    def fitness(self, whale: np.ndarray, alpha: float = 0.5) -> float:
        """
        Hàm mục tiêu: Max-min fairness
        α: trọng số (0=chỉ sensing, 1=chỉ comm, 0.5=cân bằng)
        """
        W = self.decode(whale)
        sinr = self.sys.calc_sinr(W)
        snr = self.sys.calc_snr(W)
        
        min_sinr_db = 10 * np.log10(np.min(sinr) + 1e-10)
        min_snr_db = 10 * np.log10(np.min(snr) + 1e-10)
        
        return alpha * min_sinr_db + (1 - alpha) * min_snr_db
    
    def optimize(self, alpha: float = 0.5):
        """Chạy WOA optimization"""
        print(f"WOA for Cell-Free ISAC: L={self.sys.L} APs, K={self.sys.K} users, T={self.sys.T} targets")
        
        # Đánh giá quần thể ban đầu
        for whale in self.whales:
            fit = self.fitness(whale, alpha)
            if fit > self.best_fit:
                self.best_fit = fit
                self.best_whale = whale.copy()
        
        # WOA main loop
        for t in range(self.max_iter):
            a = 2 - 2 * t / self.max_iter  # Giảm từ 2→0
            
            for i in range(self.n_whales):
                r1, r2 = np.random.random(), np.random.random()
                A = 2 * a * r1 - a
                C = 2 * r2
                p = np.random.random()
                
                if p < 0.5:
                    if abs(A) < 1:  # Bao vây
                        D = np.abs(C * self.best_whale - self.whales[i])
                        self.whales[i] = self.best_whale - A * D
                    else:  # Tìm kiếm
                        rand_whale = self.whales[np.random.randint(self.n_whales)]
                        D = np.abs(C * rand_whale - self.whales[i])
                        self.whales[i] = rand_whale - A * D
                else:  # Xoắn ốc
                    l = np.random.uniform(-1, 1)
                    D = np.abs(self.best_whale - self.whales[i])
                    self.whales[i] = D * np.exp(l) * np.cos(2*np.pi*l) + self.best_whale
                
                # Cập nhật best
                fit = self.fitness(self.whales[i], alpha)
                if fit > self.best_fit:
                    self.best_fit = fit
                    self.best_whale = self.whales[i].copy()
            
            self.history.append(self.best_fit)
            if (t+1) % 20 == 0:
                print(f"Iter {t+1}/{self.max_iter}: Fitness = {self.best_fit:.2f} dB")
        
        print(f"Hoàn thành! Best Fitness = {self.best_fit:.2f} dB\n")
        return self.decode(self.best_whale), self.best_fit


def evaluate(sys: CellFreeISAC, W: np.ndarray):
    """Hiển thị kết quả"""
    print("="*60)
    sinr = sys.calc_sinr(W)
    snr = sys.calc_snr(W)
    
    print("Communication SINR (dB):")
    for k in range(sys.K):
        print(f"   User {k+1}: {10*np.log10(sinr[k]):.2f} dB")
    print(f"   Min: {10*np.log10(min(sinr)):.2f} dB")
    
    print("\nSensing SNR (dB):")
    for t in range(sys.T):
        print(f"   Target {t+1}: {10*np.log10(snr[t]):.2f} dB")
    print(f"   Min: {10*np.log10(min(snr)):.2f} dB")
    
    print("\nPower per AP:")
    for l in range(sys.L):
        idx = slice(l*sys.M, (l+1)*sys.M)
        power = np.sum(np.abs(W[idx, :])**2)
        print(f"   AP {l+1}: {power:.4f} W / {sys.Pmax} W")
    print("="*60)


if __name__ == "__main__":
    np.random.seed(42)
    
    # Tham số hệ thống
    L = 4   # Số APs
    M = 4   # Số anten/AP  
    K = 3   # Số users
    T = 2   # Số targets
    
    # Tạo hệ thống
    system = CellFreeISAC(L, M, K, T, Pmax=1.0)
    
    # Chạy WOA với các alpha khác nhau
    alphas = [0.3, 0.5, 0.7]  # 0.3=ưu tiên sensing, 0.7=ưu tiên comm
    
    plt.figure(figsize=(12, 5))
    
    for alpha in alphas:
        print(f"\n{'='*60}")
        print(f"Alpha = {alpha} ({'Sensing' if alpha<0.5 else 'Comm'} priority)")
        print("="*60)
        
        woa = WOA(system, n_whales=30, max_iter=100)
        W_opt, fitness = woa.optimize(alpha)
        evaluate(system, W_opt)
        
        plt.plot(woa.history, linewidth=2, label=f'α={alpha}')
    
    plt.xlabel('Iteration', fontsize=12)
    plt.ylabel('Fitness (dB)', fontsize=12)
    plt.title('WOA Convergence - Cell-Free ISAC Beamforming', fontsize=13, fontweight='bold')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('woa_isac_result.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print("\nĐã lưu: woa_isac_result.png")
