# LSTM architecture

The routing checkpoint is `models/best_lstm_model.keras`.

- Input shape: `(24, 14)`
- First LSTM: 64 units
- First Dropout: 0.20
- Second LSTM: 32 units
- Second Dropout: 0.20
- Dense: 16 units, ReLU
- Output: 1 unit
- Optimizer: Adam
- Loss: MSE
- Initial learning rate: 0.001

Training history records seven epochs. Epoch 2 has the lowest validation loss, approximately `3.0090805012150668e-6`. The learning rate is recorded as 0.0005 beginning in epoch 5.

The final checkpoint architecture was verified by loading the `.keras` file. The notebook 06 displayed configuration has 20 epochs, while the requested verified protocol has 50 maximum configured epochs. This discrepancy is recorded and not silently resolved.
