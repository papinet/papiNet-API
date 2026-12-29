Copyright 2000 - 2026 the Confederation of European Paper Industries AISBL ("papiNet") the "Copyright Owner". All rights reserved by the Copyright Owner under the laws of the United States, Belgium, the European Economic Community, and all states, domestic and foreign. For support, more information, or to report implementation bugs, please contact papiNet at https://github.com/papinet/papiNet-API/issues.

## Tools

The `tools/` folder serves as a repository for some tools.  
papiNet makes no guarantees regarding the functionality, performance or suitability of these tools.

### How to install the _Standalone Pact Stub Server_ on Windows (without administrative rights)

1\. Download the archive `pact-stub-server-windows-x86_64.exe.gz` containing the latest version of the binary `pact-stub-server.exe` at https://github.com/pact-foundation/pact-stub-server/releases into your `\Downloads` folder.

***Note:*** You might have to click on the "Show all __ assets" link!

2\. Using the File Explorer, create a new subfolder `Pact` within the folder `C:\Users\{Username}\AppData\Local\Programs`.

3\. Unzip/Extract the file `pact-stub-server.exe` from the `pact-stub-server-windows-x86_64.exe.gz` archive into the folder `C:\Users\{Username}\AppData\Local\Programs\Pact`.

4\. From a Windows Command Prompt run the following command:

```text
rundll32.exe sysdm.cpl,EditEnvironmentVariables
```

5\ . From the "User variables for {Username}" section, click on the "New..." button to create a new variable with the name `PACT_BIN` and the value `C:\Users\{Username}\AppData\Local\Programs\Pact`.

6\. From the "User variables for {Username}" section, select the `Path` variable and click on the "Edit.." button, then click on the "New" button and add the line `%PACT_BIN%` at the end.

7\. From a new Windows Command Prompt run the following command to verify the installation:

```text
pact-stub-server --version
```

If all went well, you should get a response like this one:

```text
pact stub server version  : v0.7.0
pact specification version: v4.0
```

### `analyse-uom.js`

This script will list all the `uom` (unit of measure) within the schemas of the papiNet API OpenAPI documentation.

```text
node analyse-uom.js
```



### `analyse-uom.js`

This script will list all the `uom` (unit of measure) within the schemas of the papiNet API OpenAPI documentation.

```text
node analyse-uom.js
```

### `validate.cmd`

This script will validate all the instances within the `..\3.0.0\mock\` folder against their respective schemas from the papiNet API OpenAPI documentation.

This script is using the `yq` and `ajv` commands. The `ajv` command is using [Node.js](https://nodejs.org/en).

```text
validate.cmd
```

#### How to install `yq` on Windows without administrative rights

1\. Download the latest version of the binary `yq_windows_amd64.zip` at <https://github.com/mikefarah/yq/releases/latest>

2\. Create a new subfolder `yq` within the folder `C:\Users\{Username}\AppData\Local\Programs`.

3\. Unzip the file `yq_windows_amd64.exe` from the `yq_windows_amd64.zip` archive into the folder `C:\Users\{Username}\AppData\Local\Programs\yq` and rename it to `yq.exe`.

4\. From a Windows Command Prompt run the following command:

```text
rundll32.exe sysdm.cpl,EditEnvironmentVariables
```

5\. From the "User variables for {Username}" section, click on the "New..." button to create a new variable with the name `YQ_BIN` and the value `C:\Users\{Username}\AppData\Local\Programs\yq`.

6\. From the "User variables for {Username}" section, select the `Path` variable and click on the "Edit.." button, then click on the "New" button and add the line `%YQ_BIN%` at the end.

7\. From a **new** Windows Command Prompt run the following command to verify the installation:

```text
yq --version
```

#### How to install Node.js on Windows without administrative rights

1\. Download the latest version at <https://nodejs.org/en/download>; Click on the "Standalone Binary (.zip)" button while having selected "Windows" as _operating system_ and "x64" as _architecture_.

2\. 3\. Unzip the folder `node-v22.12.0-win-x64` from `node-v22.12.0-win-x64.zip` archive into the folder `C:\Users\{Username}\AppData\Local\Programs`.

3\. From a Windows Command Prompt run the following command:

```text
rundll32.exe sysdm.cpl,EditEnvironmentVariables
```

4\. From the "User variables for {Username}" section, click on the "New..." button to create a new variable with the name `NODE_BIN` and the value `C:\Users\{Username}\AppData\Local\Programs\node-v22.12.0-win-x64`.

5\. From the "User variables for {Username}" section, select the `Path` variable and click on the "Edit.." button, then click on the "New" button and add the line `%NODE_BIN%` at the end.

6\. From a **new** Windows Command Prompt run the following command to verify the installation:

```text
node --version
```

```text
npm --version
```

#### How to install `ajv` on Windows (without administrative rights)

```text
npm install -g ajv-cli
```

```text
npm install -g ajv-formats
```

### `check-instances-with-markdown-and-pact.py` (work in progress)

This Python script analyzes if the instances within the `..\3.0.0\mock\` folder are used within the use case file `..\3.0.0\paper-board-pulp-warehouse-logistics.md` and the Pact file `..\3.0.0\papiNet.PACT.json`.

```text
python check-instances-with-markdown-and-pact.py
```

You can install Python without administrative rights using the Python Windows Installer available at <https://www.python.org/downloads/>.

### `check-pact-against-openapi.py`

This Python script checks the example interactions of a version's Pact file (`stub/papiNet.PACT.json` or `mock/papiNet.PACT.json`) against the OpenAPI document `papiNet-API.yaml` of the same version. For each interaction it finds the matching operation, validates the path and query parameters against their declarations (undeclared or missing required query parameters, and values that do not match the parameter schema), validates the request and response bodies against their schemas, and checks that the response status code is documented. It also lists the operations that have no example in the Pact file. It works for any version folder.

```text
pip install -r requirements.txt
```

```text
python check-pact-against-openapi.py ../5.0.0
```

You can also give the two files explicitly:

```text
python check-pact-against-openapi.py ../5.0.0/papiNet-API.yaml ../5.0.0/stub/papiNet.PACT.json
```

The exit code is `0` when no problem is found, `1` otherwise. Use `--max-errors 0` to report all errors per body instead of the first 5. The `/tokens` endpoint is skipped because it is not part of the OpenAPI document.

Supported Pact specification versions are 2.x and 3.x (the query can be given as a string or as a map of values). A Pact file declaring another version is rejected.
