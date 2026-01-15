# DAX Measures Documentation

**Objective:** Create these measures to enable analytical reporting in Power BI.

## 1. Create a Key Measures Table
*Best Practice to keep measures organized.*

1.  In Power BI, click **Enter Data** (Home Ribbon).
2.  Name the table `_Key Measures`.
3.  Click **Load**.
4.  Once created, create your first measure in it, then delete the empty `Column1`.

## 2. Base Measures

### Task Counts
```dax
Total Tasks = COUNTROWS('FactTaskActivity')
```

```dax
Total Completed Tasks = 
CALCULATE(
    COUNTROWS('FactTaskActivity'), 
    'FactTaskActivity'[is_completed] = TRUE()
)
```

```dax
Total Pending Tasks = [Total Tasks] - [Total Completed Tasks]
```

### Efficiency Metrics
```dax
Completion Rate = 
DIVIDE(
    [Total Completed Tasks], 
    [Total Tasks], 
    0
)
```

```dax
Avg Time to Complete (Hours) = AVERAGE('FactTaskActivity'[time_to_complete_hours])
```

### User Metrics
```dax
Active Users = DISTINCTCOUNT('FactTaskActivity'[user_key])
```

*Note: XP is currently tracked as a lifetime snapshot in DimUser, not per task event.*
```dax
Total User XP (Snapshot) = SUM('DimUser'[total_xp])
```

```dax
Avg XP Per User = 
DIVIDE(
    [Total User XP (Snapshot)], 
    DISTINCTCOUNT('DimUser'[user_key]), 
    0
)
```

## 3. Time Intelligence Measures
*Requires `DimDate` marked as Date Table.*

```dax
Tasks Completed Last Month = 
CALCULATE(
    [Total Completed Tasks], 
    DATEADD('DimDate'[full_date], -1, MONTH)
)
```

```dax
MoM Growth = 
DIVIDE(
    [Total Completed Tasks] - [Tasks Completed Last Month], 
    [Tasks Completed Last Month], 
    0
)
```

```dax
Avg Tasks Per Day = 
DIVIDE(
    [Total Completed Tasks], 
    DISTINCTCOUNT('FactTaskActivity'[completion_date_key])
)
```

## 4. Logical Steps to Implement
1.  Go to **Report View**.
2.  Right-click `_Key Measures` table -> **New measure**.
3.  Paste the DAX formula.
4.  Set **Format**:
    - Counts: Whole Number (comma separated)
    - Rates: Percentage (1 decimal place)
    - Time/Avg: Decimal Number (1 decimal place)
