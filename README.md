<h1>SIFT: Source-Supported Functional Intent Mining for Android Library Recommendation</h1>

<p><strong>Function-aware library recommendation for Android applications using observed dependency context and source-supported functional evidence.</strong></p>

<h2>Overview</h2>

<p>
SIFT is a modular framework for Android library recommendation that combines observed dependency context with description-derived functional evidence through a shared ranking architecture. The framework evaluates three alternative representation stages that use the same downstream scoring and ranking architecture while differing in how application functionality is represented.
</p>

<p>
SIFT aims to improve library recommendation by identifying functional capabilities from application descriptions, filtering inconsistent or weakly supported statements, and constructing functional representations that complement observed library dependencies.
</p>

<h2>Stages in SIFT</h2>

<ul>
  <li>
    <strong>Stage A (Dependency Context)</strong> - Uses only observed library dependencies and candidate-conditioned attention to model dependency context.
  </li>
  <li>
    <strong>Stage B (Raw-Description Semantics)</strong> - Combines observed dependency context with semantic embeddings of raw application descriptions.
  </li>
  <li>
    <strong>Stage C (Source-Supported Functional Signal)</strong> - Extracts capability statements using a large language model (LLM), applies consensus filtering and textual-support assessment, and constructs functional representations through support-weighted aggregation.
  </li>
</ul>

<p>
All three stages share the same downstream ranking architecture, enabling comparisons between alternative application representations.
</p>

<h2>Features</h2>

<ul>
  <li><strong>Three-Stage Representation Design</strong> with a shared scoring and ranking architecture.</li>
  <li><strong>Context-Aware Recommendation</strong> using observed application dependencies and candidate-conditioned attention.</li>
  <li><strong>Description-Aware Representation</strong> for incorporating application-level semantic information.</li>
  <li><strong>LLM-Based Capability Extraction</strong> with consensus filtering and model-assessed textual support.</li>
  <li><strong>Support-Weighted Functional Aggregation</strong> for constructing structured functional representations.</li>
  <li><strong>Fixed Library Representations</strong> using deterministic one-hot encodings rather than pretrained library embeddings.</li>
  <li><strong>Fold-Specific Training and Evaluation</strong> with separate model checkpoints for individual folds.</li>
  <li><strong>Single-Command Pipeline Execution</strong> via <code>main.py</code> (train → test → metrics).</li>
</ul>

<h2>Dataset</h2>

<p>
SIFT uses the MALib dataset for Android library recommendation. The original dataset contains 61,722 applications, of which 44,873 applications are reported as successfully matched with application descriptions for functional representation construction.
</p>

<p>
The experimental pipeline consumes predefined training and testing partition files. Training and testing partitions are stored separately, and the dependency masks specified in the testing records are preserved during evaluation.
</p>

<h3>Dataset Organisation</h3>

<pre><code>
training data/
    training_0.json
    training_1.json
    training_2.json
    training_3.json
    training_4.json

testing data/
    testing_&lt;fold&gt;_&lt;rm&gt;.json

data/
    function_feature_dict.pt
</code></pre>

<p>
Here, <code>fold</code> identifies the experimental partition, and <code>rm</code> denotes the number of removed dependencies used in the hide-and-predict evaluation protocol.
</p>

<h3>Training Data Format</h3>

<p>Each training record contains the following fields:</p>

<ul>
  <li><code>app_id</code> - Application identifier.</li>
  <li><code>tpl_list</code> - Observed library dependency context.</li>
  <li><code>target_tpl</code> - Candidate third-party library.</li>
  <li><code>label</code> - Binary application-library association label.</li>
</ul>

<p>
Positive and negative training samples are supplied through the predefined training files rather than generated dynamically by the training pipeline.
</p>

<h3>Testing Data Format</h3>

<p>Each testing record contains the following fields:</p>

<ul>
  <li><code>app_id</code> - Application identifier.</li>
  <li><code>tpl_list</code> - Observed library dependencies available during prediction.</li>
  <li><code>removed_tpl_list</code> - Held-out dependencies used as evaluation ground truth.</li>
</ul>

<h2>Ranking Architecture</h2>

<p>
The ranking architecture combines observed library dependencies, a candidate library, and an application-level functional representation to estimate the relevance of the candidate library.
</p>

<ul>
  <li>Observed and candidate libraries are represented using fixed one-hot encodings.</li>
  <li>Trainable attention projections learn candidate-conditioned dependency relationships.</li>
  <li>The functional representation provides description-derived application semantics.</li>
  <li>The dependency context, functional representation, and candidate library representation are concatenated and processed by a fully connected neural network.</li>
  <li>A sigmoid output produces a relevance score for each candidate library.</li>
</ul>

<p>
The ranking architecture does not use pretrained library embeddings, explicit application-library graph construction, graph-based embeddings, or precomputed library co-occurrence matrices. Dependency relationships are learned implicitly through candidate-conditioned attention.
</p>

<h2>Functional Representation Construction</h2>

<p>
Stage C constructs a structured functional representation from application descriptions through the following operations:
</p>

<ol>
  <li><strong>Capability Extraction:</strong> Generate candidate functional capability statements through multiple LLM extraction runs.</li>
  <li><strong>Consensus Filtering:</strong> Retain capability statements supported by agreement across extraction runs.</li>
  <li><strong>Textual-Support Assessment:</strong> Assess the support for retained capability statements against the original application description.</li>
  <li><strong>Capability Encoding:</strong> Convert retained capability statements into semantic embeddings.</li>
  <li><strong>Support-Weighted Aggregation:</strong> Aggregate capability embeddings using their textual-support scores as weights.</li>
</ol>

<p>
Textual-support assessment measures whether a capability statement is supported by the application description. It does not establish whether the capability is implemented in the application source code.
</p>

<p>
When no capability statement is retained, a zero functional vector is used to represent the absence of retained functional evidence.
</p>

<p>
Precomputed application-level functional representations are loaded from the feature dictionary specified by <code>--function_feature_path</code> and retrieved using application identifiers.
</p>

<h2>Training Protocol</h2>

<p>
Each independent training execution initializes a new ranking model and optimizer. The training pipeline reads the designated training partition and optimizes the model using binary cross-entropy loss.
</p>

<ul>
  <li>Training samples are loaded from the partition specified by <code>--train_dataset</code>.</li>
  <li>Library representations are constructed using fixed one-hot encodings.</li>
  <li>Attention projections and ranking network parameters are optimized through backpropagation.</li>
  <li>No previously trained ranking model is loaded during standard training.</li>
  <li>Model and optimizer checkpoints are saved using fold-specific identifiers.</li>
</ul>

<h3>Default Training Configuration</h3>

<table>
  <thead>
    <tr>
      <th>Parameter</th>
      <th>Default Value</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Optimizer</td>
      <td>Adagrad</td>
    </tr>
    <tr>
      <td>Loss function</td>
      <td>Binary cross-entropy</td>
    </tr>
    <tr>
      <td>Learning rate</td>
      <td>0.01</td>
    </tr>
    <tr>
      <td>Weight decay</td>
      <td>0.0001</td>
    </tr>
    <tr>
      <td>Training epochs</td>
      <td>8</td>
    </tr>
    <tr>
      <td>Training batch size</td>
      <td>2048</td>
    </tr>
    <tr>
      <td>Attention heads</td>
      <td>1</td>
    </tr>
    <tr>
      <td>Functional representation dimension</td>
      <td>512</td>
    </tr>
    <tr>
      <td>Default library catalog size</td>
      <td>763</td>
    </tr>
    <tr>
      <td>Representation stage</td>
      <td>C</td>
    </tr>
  </tbody>
</table>

<p>
These values correspond to the default configuration in <code>utility/parse_args.py</code> and the supplied ranking architecture. Experimental configurations may be specified through command-line arguments and the corresponding functional feature files.
</p>

<h2>Evaluation Protocol</h2>

<p>
SIFT follows a hide-and-predict evaluation protocol in which a subset of known application dependencies is withheld and the model ranks candidate libraries using the remaining observed dependencies and application-level functional representations.
</p>

<p>The experimental pipeline supports the following masking settings:</p>

<ul>
  <li><code>rm = 1</code> - One dependency is withheld.</li>
  <li><code>rm = 3</code> - Three dependencies are withheld.</li>
  <li><code>rm = 5</code> - Five dependencies are withheld.</li>
</ul>

<p>
During inference, candidate libraries are enumerated from the configured library catalog, excluding libraries already present in the observed dependency context. Candidates are ranked according to their predicted relevance scores.
</p>

<p>
The evaluation pipeline loads the corresponding fold-specific model checkpoint, switches the model to evaluation mode, and disables gradient computation. No parameter updates are performed during testing.
</p>

<p>
The testing script stores up to 20 ranked recommendations for each application, allowing subsequent evaluation at different recommendation cutoffs.
</p>

<h2>Information Leakage and Partition Handling</h2>

<p>
The implementation separates training and testing data access. The training data loader reads the designated training partition and retrieves the corresponding application-level functional representations. It does not directly load dependency labels from the testing partition.
</p>

<p>
During inference, the ranking model receives only the observed dependency context, candidate library representation, and application-level functional representation. The held-out dependency list is accessed separately after recommendation scores have been generated and is recorded as evaluation ground truth.
</p>

<ul>
  <li>No explicit dependency graph is constructed by the ranking model.</li>
  <li>No pretrained library embedding table is used.</li>
  <li>No explicit library co-occurrence or co-usage matrix is computed by the ranking model.</li>
  <li>No full-dataset interaction matrix is supplied to the ranking model.</li>
  <li>A new ranking model and optimizer are initialized for each independent training execution.</li>
  <li>Testing uses the checkpoint associated with the corresponding fold.</li>
  <li>Held-out dependency labels are not directly supplied as model inputs during inference.</li>
</ul>

<p>
The exclusion of held-out application-library associations from preconstructed training samples depends on the integrity of the supplied dataset partitions. The training and evaluation scripts do not independently generate or validate these partitions.
</p>

<h2>Baseline Comparability</h2>

<p>
The experimental framework uses a common downstream ranking architecture for Stages A, B, and C to examine the contribution of alternative functional representations.
</p>

<p>
For comparisons with external recommendation methods, evaluation comparability depends on the use of equivalent application subsets, training and testing partitions, dependency masks, candidate library catalogs, recommendation cutoffs, and metric definitions.
</p>

<p>
The provenance of external baseline scores and their evaluation configurations must be distinguished from results generated directly by the SIFT experimental pipeline.
</p>

<h2>Requirements</h2>

<ul>
  <li>Python 3.9 or later (recommended).</li>
  <li>PyTorch.</li>
  <li>CUDA-compatible GPU (optional, recommended for faster execution).</li>
  <li>Dependencies specified in <code>requirements.txt</code>.</li>
  <li>Predefined training and testing partition files.</li>
  <li>Precomputed application-level functional feature dictionaries.</li>
</ul>

<h2>Setup</h2>

<pre><code>pip install -r requirements.txt</code></pre>

<p>
Ensure that the training partitions, testing partitions, and functional feature dictionaries are available in their corresponding directories before executing the experimental pipeline.
</p>

<h2>Run</h2>

<h3>Complete Experimental Pipeline</h3>

<p>
Run the complete pipeline (train → test → metrics) for all five folds and all supported dependency masking settings:
</p>

<pre><code>python main.py --mode all --folds 0,1,2,3,4 --rms 1,3,5 --device cuda</code></pre>

<h3>Training an Individual Fold</h3>

<pre><code>python train_model.py --train_dataset training_0.json --device cuda</code></pre>

<h3>Testing an Individual Fold</h3>

<pre><code>python test_model.py --test_dataset testing_0_3.json --device cuda</code></pre>

<p>
The testing script identifies the fold and masking setting from the testing filename and loads the corresponding fold-specific ranking model checkpoint.
</p>

<h3>Using a Specific Functional Feature Dictionary</h3>

<p>
A precomputed functional feature dictionary can be specified during training and testing using the <code>--function_feature_path</code> argument.
</p>

<pre><code>python train_model.py --train_dataset training_0.json --function_feature_path ./data/function_feature_dict.pt --device cuda</code></pre>

<pre><code>python test_model.py --test_dataset testing_0_3.json --function_feature_path ./data/function_feature_dict.pt --device cuda</code></pre>

<p>
The same representation configuration and functional feature dictionary should be used for training and testing a given experimental stage.
</p>

<h3>CPU Execution</h3>

<pre><code>python main.py --mode all --folds 0,1,2,3,4 --rms 1,3,5 --device cpu</code></pre>

<h2>Outputs</h2>

<ul>
  <li><strong>Model Checkpoints:</strong> Fold-specific trained ranking model parameters.</li>
  <li><strong>Optimizer Checkpoints:</strong> Optimizer states saved during training.</li>
  <li><strong>Recommendation Files:</strong> Ranked candidate libraries generated for individual test applications.</li>
  <li><strong>Evaluation Ground Truth:</strong> Held-out dependencies recorded alongside recommendations.</li>
  <li><strong>Metric Summaries:</strong> Final evaluation results produced during the metrics step, as configured in the experimental pipeline.</li>
</ul>

<h3>Recommendation Output Format</h3>

<p>Each recommendation record contains the following fields:</p>

<ul>
  <li><code>app_id</code> - Application identifier.</li>
  <li><code>removed_tpls</code> - Held-out dependencies used as evaluation ground truth.</li>
  <li><code>recommend_tpls</code> - Ranked recommended libraries.</li>
  <li><code>tpl_list</code> - Observed dependencies supplied during inference.</li>
</ul>

<h2>Reproducibility</h2>

<p>
To reproduce an experimental configuration, use the corresponding training and testing partitions, functional feature dictionary, library catalog configuration, model hyperparameters, and evaluation settings.
</p>

<p>
For representation-level comparisons, Stages A, B, and C should use consistent partition assignments, dependency masks, candidate library catalogs, ranking architecture, training configurations, and evaluation metrics.
</p>

<p>
The repository separates application representation construction from downstream ranking, enabling alternative functional representations to be evaluated under a common recommendation architecture.
</p>
