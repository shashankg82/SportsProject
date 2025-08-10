### Prerequisites
* Python 3.10+
* Redis server (install Memurai (Redis-compatible) and start the service)
  
  --- View bottom of this document for steps to Install & Start Memurai
### Clone + enter project
* git clone <YOUR_REPO_URL> sports_tournaments_project
* cd sports_tournaments_project/sports_project

### Create and activate Virtual env
* python -m venv venv
* .\venv\Scripts\activate

### Installing Python dependencies
pip install -r requirements.txt

### Configuring environ variables
SPORTSDB_BASE=https://www.thesportsdb.com/api/v1/json  
SPORTSDB_KEY=123    

If not using a .env loader, set them in powershell --  
$env:SPORTSDB_BASE="https://www.thesportsdb.com/api/v1/json"  
$env:SPORTSDB_KEY="123"

### Database setup

python manage.py migrate  
python manage.py migrate django_celery_beat  
python manage.py createsuperuser  

### Starting all the processes:  
* Terminal A - Django
>>  python manage.py runserver
* Terminal B – Celery worker
>> celery -A sports_project worker -l info -P solo
* Terminal C – Celery beat
>> celery -A sports_project beat -l info

**NOTE:** Make sure Redis is running before starting Celery worker or beat.

### View the Project
Visit http://127.0.0.1:8000/ (only after running the server)  

### Step-by-step: Install & start Memurai (Redis-compatible)  
* Install Chocolaty
> Set-ExecutionPolicy Bypass -Scope Process -Force
[System.Net.ServicePointManager]::SecurityProtocol = [System.Net.SecurityProtocolType]::Tls12
iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))
choco -v
* Install Memurai
> choco install memurai-developer -y
* Start the Memurai service and set it to auto-start
> Start-Service memurai
> 
> Set-Service memurai -StartupType Automatic
> 
> Get-Service memurai

