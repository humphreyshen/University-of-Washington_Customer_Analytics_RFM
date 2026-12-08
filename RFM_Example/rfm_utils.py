
import pandas as pd

def getDataFrame(df, startDate, endDate, tIDColName="ID", tDateColName="Date", tAmountColName="Amount"):
    '''
    Process the input data frame of transaction records so that the data frame can be ready for RFM scoring.
    
    Arguments:
    df - A data frame of transaction records with customer ID, dates, and the amount of money of each transaction
    startDate - the start date of transaction, the records that happened after the start date will be kept
    endDate - the end date of transaction, the records that happened after the end date will be removed. It works with the start date to set a time scope
    tIDColName - the column name which contains customer IDs in the input data frame
    tDateColName - the column name which contains transaction dates in the input data frame
    tAmountColName - the column name which contains the amount of money of each transaction in the input data frame
    
    Return Value:
    Returns a new data frame with three new columns of "Recency", "Frequency", and "Monetary". 
    The number in "Recency" is the quantity of days from the most recent transaction of a customer to the endDate; 
    The number in the "Frequency" is the quantity of transactions of a customer during the period from startDate to endDate; 
    The number in the "Monetary" is the average amount of money per transaction of a customer during that period.
    '''
    
    # Convert date columns to datetime
    df[tDateColName] = pd.to_datetime(df[tDateColName])
    startDate = pd.to_datetime(startDate)
    endDate = pd.to_datetime(endDate)
    
    # Filter transactions between startDate and endDate
    df = df[(df[tDateColName] >= startDate) & (df[tDateColName] <= endDate)]
    
    # Remove duplicate customer IDs, keeping the most recent transaction
    df = df.sort_values(by=tDateColName, ascending=False)
    newdf = df.drop_duplicates(subset=tIDColName)
    
    # Calculate Recency
    newdf['Recency'] = (endDate - newdf[tDateColName]).dt.days
    
    # Calculate Frequency
    frequency = df.groupby(tIDColName).size().reset_index(name='Frequency')
    newdf = newdf.merge(frequency, on=tIDColName)
    
    # Calculate Monetary
    monetary = df.groupby(tIDColName)[tAmountColName].sum().reset_index(name='TotalAmount')
    newdf = newdf.merge(monetary, on=tIDColName)
    newdf['Monetary'] = newdf['TotalAmount'] / newdf['Frequency']
    
    return newdf[[tIDColName, 'Recency', 'Frequency', 'Monetary']]

def scoring(df, column, r=5):
    '''
    A function to be invoked by the getIndependentScore function to score a column (Recency, Frequency, or Monetary) by dividing the sorted values into r quantile-like bins.
    
    Arguments:
    df - A data frame to be scored
    column - The column to be scored
    r - The highest point of the score
    
    Return Value:
    Returns a list of scores for the specified column.
    '''
    
    df = df.sort_values(by=column, ascending=(column == 'Recency'))
    len_df = len(df)
    score = [0] * len_df # Initialize the score list with zeros, and the length of the list is equal to the number of records in the data frame
    nr = len_df // r # Number of records per score bin
    
    for i in range(r): # Build the score bin list sequentially, from r=1 to r=r (r=5 in this case, 0,1,2,3,4)
        start = i * nr # Start from the index of the first record in the current score bin
        end = (i + 1) * nr if i < r - 1 else len_df
        score[start:end] = [r - i] * (end - start) # Doesn't include the end index. [r-i] is the list, it times (end-start) to make the length of the list equal to the number of records in the current score bin.
        # Ensure customers with the same value receive the same score
        while end < len_df and df[column].iloc[end] == df[column].iloc[end - 1]:
            score[end] = r - i
            end += 1
    
    return score

def getIndependentScore(df, r=5, f=5, m=5):
    '''
    Scoring the Recency, Frequency, and Monetary in r, f, and m in aliquots independently.
    
    Arguments:
    df - A data frame returned by the function of getDataFrame
    r - The highest point of Recency
    f - The highest point of Frequency
    m - The highest point of Monetary
    
    Return Value:
    Returns a new data frame with four new columns of "R_Score", "F_Score", "M_Score", and "Total_Score".
    '''
    
    if r <= 0 or f <= 0 or m <= 0:
        return
    
    df = df.copy()
    
    # Score Recency
    df = df.sort_values(by=['Recency', 'Frequency', 'Monetary'], ascending=[True, False, False])
    df['R_Score'] = scoring(df, 'Recency', r)
    
    # Score Frequency
    # If the Frequency is the same, then the Recency will be used to determine the score for the F score. 
    # If the Recency is also the same, then the Monetary will be used to determine the F score.
    df = df.sort_values(by=['Frequency', 'Recency', 'Monetary'], ascending=[False, True, False])
    df['F_Score'] = scoring(df, 'Frequency', f) 
    
    # Score Monetary
    df = df.sort_values(by=['Monetary', 'Recency', 'Frequency'], ascending=[False, True, False])
    df['M_Score'] = scoring(df, 'Monetary', m)
    
    # Calculate Total Score
    df['Total_Score'] = 100 * df['R_Score'] + 10 * df['F_Score'] + df['M_Score']
    
    return df
