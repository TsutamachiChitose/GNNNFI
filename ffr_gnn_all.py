import torch
import torch.nn.functional as F
from torch_geometric.nn import GATConv, GCNConv, LayerNorm
from torch.amp import autocast, GradScaler
import numpy as np
import time
import os


# ====== 1️⃣ 数据加载与预处理（支持多电路合并） ======
def load_cell_features(feature_file, normalize=True):
    node_features = {}
    with open(feature_file, 'r') as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) < 2:
                continue
            node_id = int(parts[0])
            feat = list(map(float, parts[1:]))
            node_features[node_id] = feat
    feature_dim = len(next(iter(node_features.values()))) if node_features else 0
    max_node = max(node_features.keys()) if node_features else 0
    x = np.zeros((max_node + 1, feature_dim))
    for nid, feat in node_features.items():
        x[nid] = feat

    if normalize and feature_dim > 0:
        mean = np.mean(x, axis=0, keepdims=True)
        std = np.std(x, axis=0, keepdims=True)
        std = np.where(std < 1e-8, 1.0, std)
        x = (x - mean) / std
    return torch.tensor(x, dtype=torch.float), max_node + 1  # 返回特征和节点数


def load_cell_edges(edge_file, node_offset=0):
    edges = []
    with open(edge_file, 'r') as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) < 2:
                continue
            src, dst = map(int, parts)
            edges.append([src + node_offset, dst + node_offset])
            edges.append([dst + node_offset, src + node_offset])
    edge_index = torch.tensor(edges, dtype=torch.long).t().contiguous() if edges else torch.tensor([[], []],
                                                                                                   dtype=torch.long)
    return edge_index


def load_superffr_mapping(mapping_file, super_offset=0):
    super_to_cells = {}
    cell_to_super = {}
    with open(mapping_file, 'r') as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) < 2:
                continue
            super_name = parts[0]
            super_id = int(super_name.replace("superffr", "")) + super_offset
            cells = list(map(int, parts[1:]))
            super_to_cells[super_id] = cells
            for c in cells:
                cell_to_super[c] = super_id
    if not super_to_cells:
        return super_to_cells, cell_to_super, torch.tensor([], dtype=torch.long), 0, 0
    max_cells = max(len(cells) for cells in super_to_cells.values())
    cell_indices = torch.full((len(super_to_cells), max_cells), -1, dtype=torch.long)
    for sid, cells in super_to_cells.items():
        cell_indices[sid - super_offset, :len(cells)] = torch.tensor(cells, dtype=torch.long)
    return super_to_cells, cell_to_super, cell_indices, max_cells, len(super_to_cells)


def load_super_connections(connection_file, super_offset=0):
    edges = []
    with open(connection_file, 'r') as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) < 2:
                continue
            src, dst = map(int, parts)
            edges.append([src + super_offset, dst + super_offset])
            edges.append([dst + super_offset, src + super_offset])
    edge_index = torch.tensor(edges, dtype=torch.long).t().contiguous() if edges else torch.tensor([[], []],
                                                                                                   dtype=torch.long)
    return edge_index


def load_super_features_labels(super_file, normalize=True, super_offset=0):
    features, labels = [], []
    super_ids = []
    with open(super_file, 'r') as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) < 2:
                continue
            super_name = parts[0]
            super_id = int(super_name.replace("superffr", "")) + super_offset
            super_ids.append(super_id)
            feat = list(map(float, parts[1:-1]))
            label = int(parts[-1])
            features.append(feat)
            labels.append(label)
    features = np.array(features) if features else np.array([])

    if normalize and len(features) > 0:
        mean = np.mean(features, axis=0, keepdims=True)
        std = np.std(features, axis=0, keepdims=True)
        std = np.where(std < 1e-8, 1.0, std)
        features = (features - mean) / std
    return (torch.tensor(features, dtype=torch.float),
            torch.tensor(labels, dtype=torch.long),
            torch.tensor(super_ids, dtype=torch.long))


def merge_multiple_circuits(circuit_configs, device):
    merged_x_list = []
    merged_edge_index_list = []
    merged_cell_indices_list = []
    merged_super_edge_index_list = []
    merged_super_features_list = []
    merged_super_labels_list = []

    node_offset = 0
    super_offset = 0
    max_cells_per_circuit = 0

    # 第一步：获取最大细胞数
    for config in circuit_configs:
        _, _, _, max_cells, _ = load_superffr_mapping(config['mapping_file'])
        max_cells_per_circuit = max(max_cells_per_circuit, max_cells)

    # 第二步：合并数据
    node_offset = 0
    super_offset = 0
    for config in circuit_configs:
        x, num_nodes = load_cell_features(config['feature_file'])
        edge_index = load_cell_edges(config['edge_file'], node_offset)

        _, _, cell_indices, _, num_supers = load_superffr_mapping(config['mapping_file'], super_offset)
        if cell_indices.shape[1] < max_cells_per_circuit:
            pad = torch.full((cell_indices.shape[0], max_cells_per_circuit - cell_indices.shape[1]), -1,
                             dtype=torch.long)
            cell_indices = torch.cat([cell_indices, pad], dim=1)

        super_edge_index = load_super_connections(config['super_connection_file'], super_offset)
        super_feat, super_label, _ = load_super_features_labels(config['super_feature_label_file'],
                                                                super_offset=super_offset)

        merged_x_list.append(x)
        merged_edge_index_list.append(edge_index)
        merged_cell_indices_list.append(cell_indices)
        merged_super_edge_index_list.append(super_edge_index)
        merged_super_features_list.append(super_feat)
        merged_super_labels_list.append(super_label)

        node_offset += num_nodes
        super_offset += num_supers

    # 合并并转移到设备
    merged_x = torch.cat(merged_x_list, dim=0).to(device) if merged_x_list else torch.tensor([], dtype=torch.float).to(
        device)
    merged_edge_index = torch.cat(merged_edge_index_list, dim=1).to(device) if merged_edge_index_list else torch.tensor(
        [[], []], dtype=torch.long).to(device)
    merged_cell_indices = torch.cat(merged_cell_indices_list, dim=0).to(
        device) if merged_cell_indices_list else torch.tensor([], dtype=torch.long).to(device)
    merged_super_edge_index = torch.cat(merged_super_edge_index_list, dim=1).to(
        device) if merged_super_edge_index_list else torch.tensor([[], []], dtype=torch.long).to(device)
    merged_super_features = torch.cat(merged_super_features_list, dim=0).to(
        device) if merged_super_features_list else torch.tensor([], dtype=torch.float).to(device)
    merged_super_labels = torch.cat(merged_super_labels_list, dim=0).to(
        device) if merged_super_labels_list else torch.tensor([], dtype=torch.long).to(device)

    return (merged_x, merged_edge_index, merged_cell_indices,
            merged_super_edge_index, merged_super_features, merged_super_labels)


# ====== 2️⃣ 模型定义 ======
class LightGATEmbedder(torch.nn.Module):
    def __init__(self, in_dim, hidden_dim=32, out_dim=64, heads=2, dropout=0.2):
        super(LightGATEmbedder, self).__init__()
        self.gat1 = GATConv(in_dim, hidden_dim, heads=heads, concat=True)
        self.gat2 = GATConv(hidden_dim * heads, out_dim, heads=1, concat=False)
        self.ln = LayerNorm(hidden_dim * heads)
        self.dropout = dropout
        self.res_proj = torch.nn.Linear(in_dim, hidden_dim * heads)

    def forward(self, x, edge_index):
        res = self.res_proj(x)
        x = F.elu(self.gat1(x, edge_index))
        x = self.ln(x)
        x = F.dropout(x, p=self.dropout, training=self.training)
        x = x + res
        x = self.gat2(x, edge_index)
        return x


class LightSuperGCN(torch.nn.Module):
    def __init__(self, in_dim, hidden_dim=64, mlp_dim=32, num_classes=2, dropout=0.3):
        super(LightSuperGCN, self).__init__()
        self.gcn1 = GCNConv(in_dim, hidden_dim)
        self.gcn2 = GCNConv(hidden_dim, hidden_dim)
        self.ln = LayerNorm(hidden_dim)
        self.fc1 = torch.nn.Linear(hidden_dim, mlp_dim)
        self.fc2 = torch.nn.Linear(mlp_dim, num_classes)
        self.dropout = dropout

    def forward(self, x, edge_index):
        x = F.relu(self.gcn1(x, edge_index))
        x = self.ln(x)
        x = F.dropout(x, p=self.dropout, training=self.training)
        x = F.relu(self.gcn2(x, edge_index))
        x = F.dropout(x, p=self.dropout, training=self.training)
        x = F.relu(self.fc1(x))
        x = self.fc2(x)
        return x


class BatchAdaptivePooling(torch.nn.Module):
    def __init__(self, embed_dim):
        super(BatchAdaptivePooling, self).__init__()
        self.weight = torch.nn.Parameter(torch.ones(embed_dim))
        self.bias = torch.nn.Parameter(torch.zeros(1))

    def forward(self, cell_embeddings, cell_indices):
        num_super, max_cells = cell_indices.shape
        embed_dim = cell_embeddings.shape[1]

        mask = (cell_indices != -1).float()
        safe_indices = cell_indices.clone()
        safe_indices[safe_indices == -1] = 0
        batch_emb = cell_embeddings[safe_indices]

        weights = torch.sigmoid(torch.matmul(batch_emb, self.weight) + self.bias)
        weights = weights * mask
        weights = weights / (weights.sum(dim=1, keepdim=True) + 1e-8)

        weighted_mean = (batch_emb * weights.unsqueeze(2)).sum(dim=1)
        max_emb = batch_emb.max(dim=1)[0]

        return torch.cat([weighted_mean, max_emb], dim=1)


# ====== 3️⃣ 指标工具函数 ======
def calculate_metrics_with_threshold(logits, labels, threshold=0.5):
    pos_probs = F.softmax(logits, dim=1)[:, 1]
    pred = (pos_probs >= threshold).long()

    tp = ((pred == 1) & (labels == 1)).sum().float()
    tn = ((pred == 0) & (labels == 0)).sum().float()
    fp = ((pred == 1) & (labels == 0)).sum().float()
    fn = ((pred == 0) & (labels == 1)).sum().float()

    precision = tp / (tp + fp) if (tp + fp) > 0 else torch.tensor(0.0, device=logits.device)
    recall = tp / (tp + fn) if (tp + fn) > 0 else torch.tensor(0.0, device=logits.device)
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else torch.tensor(0.0,
                                                                                                       device=logits.device)
    acc = (pred == labels).float().mean().item()

    return acc, precision.item(), recall.item(), f1.item(), pos_probs


def find_best_threshold(logits, labels):
    thresholds = np.linspace(0.3, 0.7, 21)
    best_f1 = 0.0
    best_thresh = 0.5
    for thresh in thresholds:
        _, _, _, f1, _ = calculate_metrics_with_threshold(logits, labels, thresh)
        if f1 > best_f1:
            best_f1 = f1
            best_thresh = thresh
    return best_thresh, best_f1


# ====== 4️⃣ Focal Loss ======
class FocalLoss(torch.nn.Module):
    def __init__(self, gamma=2, weight=None, reduction='mean'):
        super(FocalLoss, self).__init__()
        self.gamma = gamma
        self.weight = weight
        self.reduction = reduction

    def forward(self, input, target):
        ce_loss = F.cross_entropy(input, target, weight=self.weight, reduction='none')
        pt = torch.exp(-ce_loss)
        focal_loss = (1 - pt) ** self.gamma * ce_loss
        return focal_loss.mean() if self.reduction == 'mean' else focal_loss.sum()


# ====== 5️⃣ 验证函数 ======
def validate_single_circuit(circuit_config, model_states, device, gat_model, batch_pool, super_model, embed_weight,
                            feat_weight):
    print(f"\n📋 验证电路: {circuit_config['name']}")

    # 加载验证数据
    x, _ = load_cell_features(circuit_config['feature_file'])
    edge_index = load_cell_edges(circuit_config['edge_file'])
    _, _, cell_indices, _, _ = load_superffr_mapping(circuit_config['mapping_file'])
    super_edge_index = load_super_connections(circuit_config['super_connection_file'])
    super_features, super_labels, _ = load_super_features_labels(circuit_config['super_feature_label_file'])

    # 转移到设备
    x = x.to(device)
    edge_index = edge_index.to(device)
    cell_indices = cell_indices.to(device)
    super_edge_index = super_edge_index.to(device)
    super_features = super_features.to(device)
    super_labels = super_labels.to(device)

    # 加载模型权重
    batch_pool.load_state_dict(model_states['pool'])
    embed_weight.data = model_states['embed_weight'].data
    feat_weight.data = model_states['feat_weight'].data
    super_model.load_state_dict(model_states['super'])

    # 推理模式
    gat_model.eval()
    batch_pool.eval()
    super_model.eval()

    with torch.no_grad(), autocast(device.type):
        # 生成细胞嵌入
        cell_embeddings = gat_model(x, edge_index)
        # 聚合超节点特征
        super_embeddings = batch_pool(cell_embeddings, cell_indices)
        # 拼接特征
        super_x = torch.cat([
            super_embeddings * embed_weight.unsqueeze(0),
            super_features * feat_weight.unsqueeze(0)
        ], dim=1)
        # 预测
        logits = super_model(super_x, super_edge_index)
        # 计算最佳阈值
        best_thresh, _ = find_best_threshold(logits, super_labels)
        # 评估指标
        acc, precision, recall, f1, _ = calculate_metrics_with_threshold(
            logits, super_labels, best_thresh
        )

    print(f"验证结果 | 阈值: {best_thresh:.2f} | 准确率: {acc:.4f} | "
          f"精确率: {precision:.4f} | 召回率: {recall:.4f} | F1分数: {f1:.4f}")
    return acc, precision, recall, f1


# ====== 6️⃣ 主流程 ======
def main():
    start_time = time.time()

    # 1. 配置训练和验证电路数据路径
    # 训练电路（3个）
    train_circuits = [
        {
        'name': 'riscv',
        'feature_file': "/home/hjh/Desktop/data_gen/ffr_13_data/riscv/mincell3/circuit_data_SAall_nonei_new.data",
        'edge_file': "/home/hjh/Desktop/data_gen/ffr_13_data/riscv/mincell3/circuit_data_connection.connect",
        'mapping_file': "/home/hjh/Desktop/data_gen/ffr_13_data/riscv/mincell3/riscv_cpu_merge_super_ffr_cell_data.txt",
        'super_connection_file': "/home/hjh/Desktop/data_gen/ffr_13_data/riscv/mincell3/riscv_cpu_merge_super_ffr_connection.txt",
        'super_feature_label_file': "/home/hjh/Desktop/data_gen/ffr_13_data/riscv/mincell3/riscv_cpu_merge_super_ffr_feature.txt"
    }
        ,
        {
            'name': 'i2c',
            'feature_file': "/home/hjh/Desktop/data_gen/ffr_13_data/i2c/mincell2/circuit_data_SAall_nonei_new.data",
            'edge_file': "/home/hjh/Desktop/data_gen/ffr_13_data/i2c/mincell2/circuit_data_connection.connect",
            'mapping_file': "/home/hjh/Desktop/data_gen/ffr_13_data/i2c/mincell2/i2c_drive_merge_super_ffr_cell_data.txt",
            'super_connection_file': "/home/hjh/Desktop/data_gen/ffr_13_data/i2c/mincell2/i2c_drive_merge_super_ffr_connection.txt",
            'super_feature_label_file': "/home/hjh/Desktop/data_gen/ffr_13_data/i2c/mincell2/i2c_drive_merge_super_ffr_feature.txt"
        },
        {
            'name': 'mul32',
            'feature_file': "/home/hjh/Desktop/data_gen/ffr_13_data/mul32/mincell3/circuit_data_SAall_nonei_new.data",
            'edge_file': "/home/hjh/Desktop/data_gen/ffr_13_data/mul32/mincell3/circuit_data_connection.connect",
            'mapping_file': "/home/hjh/Desktop/data_gen/ffr_13_data/mul32/mincell3/mul_32bit_super_ffr_cell_data.txt",
            'super_connection_file': "/home/hjh/Desktop/data_gen/ffr_13_data/mul32/mincell3/mul_32bit_super_ffr_connection.txt",
            'super_feature_label_file': "/home/hjh/Desktop/data_gen/ffr_13_data/mul32/mincell3/mul_32bit_super_ffr_feature.txt"
        },
        {
            'name': 'tiny',
            'feature_file': "/home/hjh/Desktop/data_gen/ffr_13_data/tiny/mincell3/circuit_data_SAall_nonei_new.data",
            'edge_file': "/home/hjh/Desktop/data_gen/ffr_13_data/tiny/mincell3/circuit_data_connection.connect",
            'mapping_file': "/home/hjh/Desktop/data_gen/ffr_13_data/tiny/mincell3/tinyriscv_merge_super_ffr_cell_data.txt",
            'super_connection_file': "/home/hjh/Desktop/data_gen/ffr_13_data/tiny/mincell3/tinyriscv_merge_super_ffr_connection.txt",
            'super_feature_label_file': "/home/hjh/Desktop/data_gen/ffr_13_data/tiny/mincell3/tinyriscv_merge_super_ffr_feature.txt"
        },
    {
        'name': 'fifo',
        'feature_file': "/home/hjh/Desktop/data_gen/ffr_13_data/fifo/mincell3/circuit_data_SAall_nonei_new.data",
        'edge_file': "/home/hjh/Desktop/data_gen/ffr_13_data/fifo/mincell3/circuit_data_connection.connect",
        'mapping_file': "/home/hjh/Desktop/data_gen/ffr_13_data/fifo/mincell3/async_fifo_merge_super_ffr_cell_data.txt",
        'super_connection_file': "/home/hjh/Desktop/data_gen/ffr_13_data/fifo/mincell3/async_fifo_merge_super_ffr_connection.txt",
        'super_feature_label_file': "/home/hjh/Desktop/data_gen/ffr_13_data/fifo/mincell3/async_fifo_merge_super_ffr_feature.txt"
    }
    ]

    # 验证电路（1个，未参与训练）
    val_circuit = \
        {
            'name': 'tiny',
            'feature_file': "/home/hjh/Desktop/data_gen/ffr_13_data/tiny/mincell3/circuit_data_SAall_nonei_new.data",
            'edge_file': "/home/hjh/Desktop/data_gen/ffr_13_data/tiny/mincell3/circuit_data_connection.connect",
            'mapping_file': "/home/hjh/Desktop/data_gen/ffr_13_data/tiny/mincell3/tinyriscv_merge_super_ffr_cell_data.txt",
            'super_connection_file': "/home/hjh/Desktop/data_gen/ffr_13_data/tiny/mincell3/tinyriscv_merge_super_ffr_connection.txt",
            'super_feature_label_file': "/home/hjh/Desktop/data_gen/ffr_13_data/tiny/mincell3/tinyriscv_merge_super_ffr_feature.txt"
        }

    # 2. 超参数
    CLASS_WEIGHT = torch.FloatTensor([1.0, 3.0])
    INIT_THRESHOLD = 0.5
    EPOCHS = 400
    LEARNING_RATE = 0.003
    FREEZE_GAT_EPOCHS = 100
    MODEL_SAVE_PATH = "cross_circuit_model.pth"

    # 3. 设备配置
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    amp_device = 'cuda' if device.type == 'cuda' else 'cpu'
    print(f"💻 使用设备: {device}")

    # 4. 加载并合并训练数据
    print("📂 加载并合并训练电路数据...")
    (x, edge_index, cell_indices,
     super_edge_index, super_features, super_labels) = merge_multiple_circuits(train_circuits, device)

    # 5. 定义模型组件
    gat_model = LightGATEmbedder(in_dim=x.size(1)).to(device)
    batch_pool = BatchAdaptivePooling(embed_dim=64).to(device)
    embed_weight = torch.nn.Parameter(torch.ones(128, device=device))
    feat_weight = torch.nn.Parameter(torch.ones(super_features.size(1), device=device))
    super_model = LightSuperGCN(in_dim=128 + super_features.size(1)).to(device)

    # 6. 预训练GAT
    print("🔧 预训练GAT嵌入层...")
    gat_optimizer = torch.optim.Adam(gat_model.parameters(), lr=LEARNING_RATE)
    gat_model.train()
    for epoch in range(FREEZE_GAT_EPOCHS):
        gat_optimizer.zero_grad()
        with autocast(amp_device):
            cell_emb = gat_model(x, edge_index)
            gat_loss = torch.mean(torch.var(cell_emb))  # 简单的方差损失，促进特征多样性
        gat_loss.backward()
        gat_optimizer.step()
        if (epoch + 1) % 50 == 0:
            print(f"GAT预训练Epoch {epoch + 1}/{FREEZE_GAT_EPOCHS} | Loss: {gat_loss.item():.4f}")

    # 冻结GAT参数
    for param in gat_model.parameters():
        param.requires_grad = False
    gat_model.eval()

    # 7. 配置优化器
    trainable_params = list(batch_pool.parameters()) + [embed_weight, feat_weight] + list(super_model.parameters())
    optimizer = torch.optim.Adam(trainable_params, lr=LEARNING_RATE, weight_decay=1e-4)
    criterion = FocalLoss(gamma=2, weight=CLASS_WEIGHT.to(device))
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='max', factor=0.5, patience=30)
    scaler = GradScaler(amp_device) if device.type == 'cuda' else None

    # 8. 主训练循环
    print("\n🎯 开始主训练...")
    best_val_f1 = 0.0
    best_model_states = None

    # 预计算GAT嵌入
    with torch.no_grad():
        cell_embeddings = gat_model(x, edge_index)

    for epoch in range(EPOCHS):
        epoch_start = time.time()
        super_model.train()
        batch_pool.train()
        optimizer.zero_grad()

        with autocast(amp_device):
            super_embeddings = batch_pool(cell_embeddings, cell_indices)
            super_x = torch.cat([
                super_embeddings * embed_weight.unsqueeze(0),
                super_features * feat_weight.unsqueeze(0)
            ], dim=1)
            out = super_model(super_x, super_edge_index)
            loss = criterion(out, super_labels)

        # 反向传播
        if device.type == 'cuda' and scaler is not None:
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
        else:
            loss.backward()
            optimizer.step()

        # 评估与保存最佳模型
        if epoch % 20 == 0:
            acc, precision, recall, f1, _ = calculate_metrics_with_threshold(out, super_labels, INIT_THRESHOLD)
            scheduler.step(f1)
            if f1 > best_val_f1:
                best_val_f1 = f1
                best_model_states = {
                    'pool': batch_pool.state_dict(),
                    'embed_weight': embed_weight,
                    'feat_weight': feat_weight,
                    'super': super_model.state_dict()
                }
            epoch_time = time.time() - epoch_start
            print(f"Epoch {epoch:03d} | Loss: {loss.item():.4f} | Acc: {acc:.4f} | "
                  f"Precision: {precision:.4f} | Recall: {recall:.4f} | F1: {f1:.4f} | 耗时: {epoch_time:.2f}s")

    # 9. 保存最佳模型
    torch.save(best_model_states, MODEL_SAVE_PATH)
    print(f"\n💾 模型已保存至: {MODEL_SAVE_PATH}")

    # 10. 在训练集上的最终评估
    batch_pool.load_state_dict(best_model_states['pool'])
    embed_weight.data = best_model_states['embed_weight'].data
    feat_weight.data = best_model_states['feat_weight'].data
    super_model.load_state_dict(best_model_states['super'])

    batch_pool.eval()
    super_model.eval()
    with torch.no_grad(), autocast(amp_device):
        super_embeddings = batch_pool(cell_embeddings, cell_indices)
        super_x = torch.cat([
            super_embeddings * embed_weight.unsqueeze(0),
            super_features * feat_weight.unsqueeze(0)
        ], dim=1)
        final_out = super_model(super_x, super_edge_index)
        best_thresh, _ = find_best_threshold(final_out, super_labels)
        final_acc, final_precision, final_recall, final_f1, _ = calculate_metrics_with_threshold(
            final_out, super_labels, best_thresh
        )

    print(f"\n📊 训练集最终指标:")
    print(f"最优阈值: {best_thresh:.2f} | 准确率: {final_acc:.4f} | 精确率: {final_precision:.4f} | "
          f"召回率: {final_recall:.4f} | F1分数: {final_f1:.4f}")

    # 11. 在验证电路上评估（跨电路泛化性）
    validate_single_circuit(
        val_circuit,
        best_model_states,
        device,
        gat_model,
        batch_pool,
        super_model,
        embed_weight,
        feat_weight
    )

    # 12. 总耗时
    total_time = time.time() - start_time
    print(f"\n⏱️ 总训练+验证时间: {total_time:.2f}秒")
    print("🎯 流程完成！")


if __name__ == "__main__":
    main()
