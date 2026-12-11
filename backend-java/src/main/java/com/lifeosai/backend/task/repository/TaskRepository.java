package com.lifeosai.backend.task.repository;
import com.lifeosai.backend.task.entity.Task;import org.springframework.data.jpa.repository.*;import java.util.Optional;
public interface TaskRepository extends JpaRepository<Task,Long>,JpaSpecificationExecutor<Task>{Optional<Task> findByIdAndOwner_Id(Long id,Long ownerId);}
