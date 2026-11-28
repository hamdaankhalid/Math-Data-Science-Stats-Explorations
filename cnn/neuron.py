from dataclasses import dataclass
from random import Random
from abc import ABC, abstractmethod
import math


class Activation(ABC):
  @abstractmethod
  def process(self, x: float) -> float:
    pass

  @abstractmethod
  def derivative(self, x: float) -> float:
    pass


class Relu(Activation):
  def process(self, x):
    return max(0, x)

  def derivative(self, x):
    return 1 if x > 0 else 0 


class Linear(Activation):
  def process(self, x):
    return x

  def derivative(self, x):
    return 1


class Loss(ABC):
  @abstractmethod
  def loss(self, y_pred: list[float], y: list[float]) -> float: ...

  @abstractmethod
  def derivative(self, y_pred: list[float], y: list[float]) -> list[float]: ...


class MSE(Loss):
  def loss(self, y_pred, y):
    return sum((p - t) ** 2 for p, t in zip(y_pred, y)) / len(y)

  def derivative(self, y_pred, y):
    # dL/dp_j = 2 * (p_j - t_j) / N
    return [2 * (p - t) / len(y) for p, t in zip(y_pred, y)]


# TODO: need to review this
class SoftmaxCrossEntropy(Loss):
  def loss(self, y_pred, y):
    p = self.softmax(y_pred)
    return -sum(t * math.log(pi + 1e-12) for pi, t in zip(p, y))

  def derivative(self, y_pred, y):
    return [pi - t for pi, t in zip(self.softmax(y_pred), y)]

  def softmax(self, z: list[float]) -> list[float]:
    m = max(z)                          # subtract max so exp doesn't overflow
    e = [math.exp(v - m) for v in z]
    s = sum(e)
    return [v / s for v in e]


class Neuron:
  def __init__(self, num_inputs, activation_func):
    random = Random()
    self.weights: list[float] = [random.uniform(-0.1, 0.1) for _ in range(0, num_inputs)]
    self.bias: float = 0
    self.activation_func: Activation = activation_func
    self.last_input: list[float] = None
    self.last_z: float = None

  def predict(self, input: list[float], forward_mode: bool = True) -> float:
    if (len(input)!= len(self.weights)):
      raise Exception()
    if (forward_mode):
      self.last_input = input
    res = 0
    for w, x in zip(self.weights, input):
      res += w*x
    res += self.bias
    if (forward_mode):
      self.last_z = res
    return self.activation_func.process(res)

  # The rule is: backward should take a gradient shaped like the output predict returned. 
  # Each output gets its own gradient.
  # TODO: genuinely wtf is hapening here? This needs more studying by me
  def backward(self, grad_output: float, learning_rate: float) -> list[float]:
    # Step 1: use last_z to pass the blame through the activation
    # This turns "how wrong the output was" into "how wrong the weighted sum was."
    dz = grad_output * self.activation_func.derivative(self.last_z)
    grad_input = [dz * w for w in self.weights]
    for i in range(len(self.weights)):
      self.weights[i] -= learning_rate * dz * self.last_input[i]
    self.bias -= learning_rate * dz
    return grad_input


class Layer:
  def __init__(self, inputs_per_neuron, num_neurons, activation_func):
    self.neurons: list[Neuron] = [Neuron(inputs_per_neuron, activation_func) for _ in range(0, num_neurons)]

  def forward(self, xs: list[float], forward_mode: bool) -> list[float]:
      return [neuron.predict(xs, forward_mode) for neuron in self.neurons]

  def backward(self, grads: list[float], learning_rate: float) -> list[float]:
    grad_input = [0.0] * len(self.neurons[0].weights)
    for neuron, g in zip(self.neurons, grads):
      for i, gi in enumerate(neuron.backward(g, learning_rate)):
        grad_input[i] += gi
    return grad_input


@dataclass
class LayerConfig:
  neuron_count: int
  activation_func: Activation 


class Network:
  def __init__(self, input_size: int, layer_configs: list[LayerConfig]):
    self.layers: list[Layer] = []
    # Each layer's inputs_per_neuron is the previous layer's output count, which starts at input_size
    last_layer_output_cnt=input_size
    for layer_conf in layer_configs:
      layer = Layer(inputs_per_neuron=last_layer_output_cnt, num_neurons=layer_conf.neuron_count, activation_func=layer_conf.activation_func)
      last_layer_output_cnt = len(layer.neurons)
      self.layers.append(layer)

  def train(self, xs: list[list[float]], ys: list[list[float]], epochs: int, learning_rate: float, loss: Loss) -> None: 
    rand = Random()
    for epoch in range(0, epochs):
      pairs = list(zip(xs, ys))
      rand.shuffle(pairs)
      for x, y in pairs:
        grads = loss.derivative(self._forward(x), y)
        self._backward(grads, learning_rate)
      if epoch % 100 == 0:
        total = sum(loss.loss(self._forward(x, False), y) for x, y in zip(xs, ys)) / len(xs)
        print(f"Epoch {epoch} Loss: {total}")

  def predict(self, x: list[float]) -> list[float]:
    return self._forward(x, False)

  def _forward(self, x: list[float], forward_mode: bool = True) -> list[float]:
    # forward pass, when we send data every x goes to every neuron in the next layer and then forward?
    for layer in self.layers:
      x = layer.forward(x, forward_mode)   # every neuron sees all of x
    return x

  def _backward(self, grad_output: list[float], learning_rate: float) -> None:
    for layer in reversed(self.layers):
      grad_output = layer.backward(grad_output, learning_rate)


def train_for_line():
  """
  Single experiment to see if we can train a neuron to identify a single line arbitrary
  """
  # line to fit: y = -6*x - 9
  def actual_line(x: float) -> float:
    return -6 * x + (-9)
  rand = Random()
  network = Network(1, [LayerConfig(1, Linear())])
  x_train = [[rand.random()] for _ in range(1000)]
  y_train = [[actual_line(i[0])] for i in x_train]
  network.train(x_train, y_train, 10, 0.01, MSE())
  # rpint result of training
  internals = network.layers[0].neurons[0]
  print(internals.weights[0])
  print(internals.bias)


def train_classifier():
  """
  Classify 2D points into 3 clusters. Each cluster is a cloud of points around its own center.
  """
  rand = Random(0)
  centers = [(-0.6, -0.5), (0.6, -0.5), (0.0, 0.6)]
  num_classes = len(centers)

  def make_data(n_per_class: int):
    xs, ys, labels = [], [], []
    for cls, (cx, cy) in enumerate(centers):
      for _ in range(n_per_class):
        xs.append([cx + rand.gauss(0, 0.25), cy + rand.gauss(0, 0.25)])
        one_hot = [0.0] * num_classes
        one_hot[cls] = 1.0
        ys.append(one_hot)
        labels.append(cls)
    return xs, ys, labels

  def accuracy(network: Network, xs, labels) -> float:
    correct = 0
    for x, label in zip(xs, labels):
      logits = network.predict(x)
      if logits.index(max(logits)) == label:
        correct += 1
    return correct / len(xs)

  x_train, y_train, train_labels = make_data(100)
  x_test, _, test_labels = make_data(30)  # unseen points to check it generalizes

  loss = SoftmaxCrossEntropy()
  network = Network(2, [LayerConfig(16, Relu()), LayerConfig(num_classes, Linear())])
  print(f"Accuracy before training: {accuracy(network, x_test, test_labels):.0%}")
  network.train(x_train, y_train, 301, 0.05, loss)
  print(f"Train accuracy: {accuracy(network, x_train, train_labels):.0%}")
  print(f"Test accuracy:  {accuracy(network, x_test, test_labels):.0%}")

  # a few sample predictions with confidence
  for point in [[-0.6, -0.5], [0.6, -0.5], [0.0, 0.6], [0.0, -0.1]]:
    probs = loss.softmax(network.predict(point))
    cls = probs.index(max(probs))
    print(f"{point} -> class {cls} ({probs[cls]:.0%} confident)")


# train_for_line()
# train_classifier()