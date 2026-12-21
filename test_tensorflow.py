
import tensorflow as tf

print("TensorFlow version:", tf.__version__)

# Test basic tensor operation
a = tf.constant([[1.0, 2.0], [3.0, 4.0]])
b = tf.constant([[1.0, 1.0], [1.0, 1.0]])

result = tf.matmul(a, b)

print("\nTensorFlow calculation result:")
print(result.numpy())

# Check available devices
print("\nAvailable devices:")
for device in tf.config.list_physical_devices():
    print(device)

# Check GPU
gpus = tf.config.list_physical_devices("GPU")
print("\nGPU available:", len(gpus) > 0)
